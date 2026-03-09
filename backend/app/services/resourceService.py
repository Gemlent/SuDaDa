import datetime
from sqlalchemy import func, or_
from app.models.resourceModels import Resource, ResourceLike, ResourceFavorite
from app.extensions import db
from app.utils.context import get_current_user_id  # 对应 CurrentHolder
import oss2
import os
import uuid
from flask import current_app
from app.utils.file_utils import save_upload_file, validate_file_type
from werkzeug.utils import secure_filename

ALLOWED_EXTENSIONS = {
    'pdf': ['pdf'],
    'doc': ['doc', 'docx'],
    'ppt': ['ppt', 'pptx'],
    'zip': ['zip', 'rar', '7z'],
    'other': []  # 其他类型不做限制
}

def validate_file_type(file, file_type):
    """检查文件扩展名是否匹配选择的类型"""
    if file_type == 'other':
        return True
    ext = os.path.splitext(file.filename)[1].lower().lstrip('.')
    allowed = ALLOWED_EXTENSIONS.get(file_type, [])
    return ext in allowed

class ResourceService:

    @staticmethod
    def page_query(params):
        from app.models.resourceModels import ResourceLike, ResourceFavorite
        from app.utils.context import get_current_user_id

        page = params.get('page', 1)
        page_size = params.get('pageSize', 10)
        user_id = get_current_user_id()  # 获取当前登录用户ID（可能为None）

        query = Resource.query.filter(Resource.status == 1)
        
        # 筛选逻辑...
        if params.get('q'):
            q = f"%{params.get('q')}%"
            query = query.filter(or_(Resource.title.like(q), Resource.description.like(q)))
        if params.get('types'):
            query = query.filter(Resource.type.in_(params.get('types')))
        if params.get('tags'):
            for tag in params['tags']:
                query = query.filter(Resource.tags.like(f"%{tag}%"))
        
        # 排序
        if params.get('sortBy') == 'popular':
            query = query.order_by(Resource.like_count.desc())
        elif params.get('sortBy') == 'downloads':
            query = query.order_by(Resource.download_count.desc())
        else:  # latest 或其他
            query = query.order_by(Resource.id.desc())  # 或按创建时间
        
        pagination = query.paginate(page=page, per_page=page_size, error_out=False)
        items = pagination.items

        # 如果用户已登录，查询点赞和收藏状态
        if user_id:
            # 获取所有资源ID
            resource_ids = [r.id for r in items]
            # 查询点赞记录
            likes = ResourceLike.query.filter(
                ResourceLike.resource_id.in_(resource_ids),
                ResourceLike.user_id == user_id
            ).all()
            liked_ids = {like.resource_id for like in likes}
            # 查询收藏记录
            favorites = ResourceFavorite.query.filter(
                ResourceFavorite.resource_id.in_(resource_ids),
                ResourceFavorite.user_id == user_id
            ).all()
            favorited_ids = {fav.resource_id for fav in favorites}
        else:
            liked_ids = set()
            favorited_ids = set()

        # 为每个资源添加状态
        rows = []
        for res in items:
            res_dict = {c.name: getattr(res, c.name) for c in res.__table__.columns}
            res_dict['is_liked'] = res.id in liked_ids if user_id else False
            res_dict['is_favorited'] = res.id in favorited_ids if user_id else False
            # 在构造 rows 列表时，对 cover 字段处理
            if res.cover:
                res_dict['cover'] = current_app.config['BASE_URL'] + res.cover
            else:
                res_dict['cover'] = None
            rows.append(res_dict)

        return {
            "total": pagination.total,
            "rows": rows
        }
    @staticmethod
    def preview(resource_id):
        """预览逻辑"""
        res = Resource.query.get(resource_id)
        if not res:
            return {"error": "not_found"}
        
        # 增加浏览量 (对应 mapper.incViewCount)
        res.view_count += 1
        db.session.commit()

        if res.type.lower() == 'link':
            return {"mode": "link", "url": res.url}
        if res.type.lower() == 'zip':
            return {"error": "preview_not_supported"}
            
        return {"previewUrl": res.url, "expiresIn": 3600}

    @staticmethod
    def create_file(file, user_id, **dto):
        """
        上传文件资源
        :param file: FileStorage 对象
        :param user_id: 用户ID
        :param dto: 其他参数（title, desc, type, tags, cover, cover_file 等）
        :return: 新资源ID
        """
        # 文件类型校验
        file_type = dto.get('type')
        if not validate_file_type(file, file_type):
            allowed = ALLOWED_EXTENSIONS.get(file_type, [])
            raise ValueError(f"文件类型与所选资源类型不匹配，允许的扩展名：{allowed}")

        # 保存主文件
        sub_dir = str(user_id)
        file_url, file_path = save_upload_file(file, sub_dir)

        # 处理封面图片（如果有）
        cover_file = dto.get('cover_file')  # 假设前端将封面图片文件也放在请求中
        cover_url = None
        if cover_file:
            cover_url, _ = save_upload_file(cover_file, sub_dir)

        # 获取文件大小（字节）
        file_size = os.path.getsize(file_path)

        new_res = Resource(
            user_id=user_id,
            title=dto.get('title'),
            description=dto.get('desc'),
            type=file_type,
            cover=cover_url or dto.get('cover'),  # 优先使用上传的封面文件，否则使用传入的封面URL
            tags=",".join(dto.get('tags', [])) if isinstance(dto.get('tags'), list) else dto.get('tags'),
            url=file_url,
            size=file_size,
            status=1,
            view_count=0,
            like_count=0,
            favorite_count=0,
            download_count=0,
            comment_count=0
        )
        db.session.add(new_res)
        db.session.commit()
        return new_res.id

    @staticmethod
    def create_link(dto):
        """外链上传 (对应 createLink)"""
        user_id = get_current_user_id()
        new_res = Resource(
            user_id=user_id,
            title=dto.get('title'),
            description=dto.get('desc'),
            type='link',
            url=dto.get('url'),
            cover=dto.get('cover'),
            tags=",".join(dto.get('tags', [])) if isinstance(dto.get('tags'), list) else dto.get('tags'),
            size=0,
            status=1
        )
        db.session.add(new_res)
        db.session.commit()
        return new_res.id

    @staticmethod
    def download_url(resource_id):
        res = Resource.query.get(resource_id)
        if not res:
            return {"error": "not_found"}
        res.download_count += 1
        db.session.commit()
        # 拼接完整URL
        full_url = current_app.config['BASE_URL'] + res.url
        return {"url": full_url, "expiresIn": 3600}

    @staticmethod
    def like(resource_id):
        """点赞 (对应 like)"""
        user_id = get_current_user_id()
        # 1. 主表计数加 1
        res = Resource.query.get(resource_id)
        res.like_count += 1
        
        # 2. 插入点赞记录 (likeMapper.insert)
        new_like = ResourceLike(resource_id=resource_id, user_id=user_id)
        db.session.add(new_like)
        
        db.session.commit()
        return {"likeCount": res.like_count, "like": True}

    @staticmethod
    def unlike(resource_id):
        """取消点赞 (对应 unlike)"""
        user_id = get_current_user_id()
        res = Resource.query.get(resource_id)
        
        # 计数减 1 (确保不小于 0)
        if res.like_count > 0:
            res.like_count -= 1
            
        # 删除点赞记录 (Java 代码里写的是 insert，但在逻辑上取消点赞应该是 delete)
        ResourceLike.query.filter_by(resource_id=resource_id, user_id=user_id).delete()
        
        db.session.commit()
        return {"likeCount": res.like_count, "like": False}

    @staticmethod
    def favorite(resource_id):
        """收藏"""
        user_id = get_current_user_id()
        res = Resource.query.get(resource_id)
        res.favorite_count += 1
        
        new_fav = ResourceFavorite(resource_id=resource_id, user_id=user_id)
        db.session.add(new_fav)
        
        db.session.commit()
        return {"favoriteCount": res.favorite_count, "favorite": True}

    @staticmethod
    def unfavorite(resource_id):
        """取消收藏"""
        user_id = get_current_user_id()
        res = Resource.query.get(resource_id)
        
        if res.favorite_count > 0:
            res.favorite_count -= 1
            
        ResourceFavorite.query.filter_by(resource_id=resource_id, user_id=user_id).delete()
        
        db.session.commit()
        return {"favoriteCount": res.favorite_count, "favorite": False}

    @staticmethod
    def ai_plan(resource_id):
        return {"html": "<h3>7 日学习计划</h3><ul><li>Day1：快速通读与目录建立</li><li>Day2-3：重点章节精读</li><li>Day4：动手实践</li><li>Day5：错题/难点回顾</li><li>Day6：输出总结</li><li>Day7：答疑与扩展</li></ul>"}

    @staticmethod
    def ai_summary(resource_id):
        res = Resource.query.get(resource_id)
        title = res.title if res else f"资源#{resource_id}"
        return {"html": f"<p><strong>要点：</strong></p><ol><li>主题：{title}</li><li>核心内容：自动摘要占位</li><li>适合人群：入门/进阶</li></ol>"}

    @staticmethod
    def tag_list():
        """标签聚合 (对应 mapper.allTags)"""
        # 获取所有非空的 tags 字段
        raw_tags = db.session.query(Resource.tags).filter(Resource.tags != None).all()
        
        tag_set = set()
        for (tag_str,) in raw_tags:
            if tag_str:
                # 拆分逗号并去重
                parts = [t.strip() for t in tag_str.split(',') if t.strip()]
                tag_set.update(parts)
                
        return {"items": list(tag_set)}
    
    @staticmethod
    def get_detail(resource_id, user_id=None):
        res = Resource.query.get(resource_id)
        if not res or res.status != 1:
            return None
        
        # 增加浏览量
        res.view_count += 1
        db.session.commit()
        
        data = {c.name: getattr(res, c.name) for c in res.__table__.columns}
        # 字段名转换
        field_mapping = {
            'user_id': 'userId',
            'create_time': 'createTime',
            'update_time': 'updateTime',
            'view_count': 'viewCount',
            'like_count': 'likeCount',
            'favorite_count': 'favoriteCount',
            'download_count': 'downloadCount',
            'comment_count': 'commentCount',
        }
        formatted = {}
        for key, value in data.items():
            new_key = field_mapping.get(key, key)
            formatted[new_key] = value
        
        # 处理封面
        if res.cover:
            formatted['cover'] = current_app.config['BASE_URL'] + res.cover
        else:
            formatted['cover'] = None
        
        # 添加互动状态
        if user_id:
            formatted['isLiked'] = ResourceLike.query.filter_by(resource_id=resource_id, user_id=user_id).first() is not None
            formatted['isFavorited'] = ResourceFavorite.query.filter_by(resource_id=resource_id, user_id=user_id).first() is not None
        else:
            formatted['isLiked'] = False
            formatted['isFavorited'] = False
        
        return formatted
    @staticmethod
    def delete_resource(resource_id, user_id):
        res = Resource.query.get(resource_id)
        if not res or res.status != 1:
            return False
        if res.user_id != user_id:
            return False
        res.status = 0
        db.session.commit()
        return True