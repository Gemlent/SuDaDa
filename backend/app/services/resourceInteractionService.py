from app.models.resourceModels import ResourceComment, Resource, ResourceLike
from app.extensions import db
from sqlalchemy import desc

class ResourceInteractionService:

    @staticmethod
    def add_comment(resource_id, user_id, content):
        comment = ResourceComment(
            resource_id=resource_id,
            user_id=user_id,
            content=content,
            status=1
        )
        db.session.add(comment)
        # 更新资源的评论计数
        resource = Resource.query.get(resource_id)
        if resource:
            resource.comment_count = (resource.comment_count or 0) + 1
        db.session.commit()
        return comment

    @staticmethod
    def get_comments(resource_id, user_id=None, page=1, size=20):
        query = ResourceComment.query.filter_by(
            resource_id=resource_id,
            status=1
        ).order_by(desc(ResourceComment.create_time))
        pagination = query.paginate(page=page, per_page=size, error_out=False)
        comments = []
        
        # 如果用户已登录，查询其点赞的评论ID
        liked_comment_ids = set()
        if user_id and pagination.items:
            # 导入 ResourceCommentLike
            from app.models.resourceModels import ResourceCommentLike
            likes = ResourceCommentLike.query.filter(
                ResourceCommentLike.user_id == user_id,
                ResourceCommentLike.comment_id.in_([c.id for c in pagination.items])
            ).all()
            liked_comment_ids = {like.comment_id for like in likes}
        
        for c in pagination.items:
            comments.append({
                'id': c.id,
                'userId': c.user_id,
                'content': c.content,
                'likeCount': c.like_count,
                'isLiked': c.id in liked_comment_ids if user_id else False,
                'createTime': c.create_time.strftime('%Y-%m-%d %H:%M:%S') if c.create_time else None,
            })
        return {
            'list': comments,
            'total': pagination.total,
            'page': pagination.page,
            'pageSize': pagination.per_page
        }

    @staticmethod
    def delete_comment(comment_id, user_id):
        comment = ResourceComment.query.get(comment_id)
        if not comment or comment.status != 1:
            return False
        # 权限检查：评论作者或资源作者
        resource = Resource.query.get(comment.resource_id)
        if comment.user_id != user_id and resource.user_id != user_id:
            return False
        comment.status = 0
        # 更新资源评论数
        if resource:
            resource.comment_count = max(0, (resource.comment_count or 0) - 1)
        db.session.commit()
        return True

    @staticmethod
    def toggle_comment_like(comment_id, user_id):
        from app.models.resourceModels import ResourceCommentLike, ResourceComment
        
        comment = ResourceComment.query.get(comment_id)
        if not comment or comment.status != 1:
            return {"success": False, "message": "评论不存在"}
        
        # 查找现有点赞记录
        like = ResourceCommentLike.query.filter_by(comment_id=comment_id, user_id=user_id).first()
        if like:
            # 取消点赞
            db.session.delete(like)
            comment.like_count = max(0, (comment.like_count or 0) - 1)
            liked = False
        else:
            # 点赞
            like = ResourceCommentLike(comment_id=comment_id, user_id=user_id)
            db.session.add(like)
            comment.like_count = (comment.like_count or 0) + 1
            liked = True
        db.session.commit()
        return {"success": True, "liked": liked, "likeCount": comment.like_count}