# app/services/user_service.py
from app.models.userModels import User
from app.extensions import db

class UserService:
    @staticmethod
    def get_info(user_id):
        """获取当前用户信息"""
        user = User.query.get(user_id)
        if not user:
            return None
        # 返回字典，对应 LoginVO 或者是 UserSimple 的结构
        return {
            "id": user.id,
            "username": user.username,
            "name": user.name,
            "phone": user.phone,
            "email": user.email,
            "avatar": user.avatar,
            "introduction": user.introduction,
            "location": user.location,
            "role": user.role,
            "company": user.company,
            "education": user.education,
            "website": user.website,
            "github": user.github,
            "wechat": user.wechat
        }

    @staticmethod
    def update_info(user_id, data):
        user = User.query.get(user_id)
        if not user:
            raise Exception("用户不存在")
        
        if 'name' in data: user.name = data['name']
        if 'avatar' in data: user.avatar = data['avatar']
        if 'introduction' in data: user.introduction = data['introduction']
        if 'phone' in data: user.phone = data['phone']
        if 'email' in data: user.email = data['email']
        # 新增字段
        if 'location' in data: user.location = data['location']
        if 'role' in data: user.role = data['role']
        if 'company' in data: user.company = data['company']
        if 'education' in data: user.education = data['education']
        if 'website' in data: user.website = data['website']
        if 'github' in data: user.github = data['github']
        if 'wechat' in data: user.wechat = data['wechat']
        
        db.session.commit()
        return UserService.get_info(user_id)
    
    @staticmethod
    def update_password(user_id, old_pwd, new_pwd):
        """修改密码逻辑"""
        user = User.query.get(user_id)
        if not user:
            raise Exception("用户不存在")
            
        # 1. 校验旧密码 (注意：这里目前是明文比对，和你数据库现状一致)
        if user.password != old_pwd:
            raise Exception("原密码错误，请检查")
            
        # 2. 校验新密码不能和旧密码一样 (可选)
        if old_pwd == new_pwd:
            raise Exception("新密码不能与原密码相同")
            
        # 3. 更新密码
        user.password = new_pwd
        db.session.commit()
        
        return True