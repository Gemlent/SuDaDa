from flask import request, jsonify, g, current_app
from app.utils.jwt_utils import parse_token
from app.models.userModels import User
from app.utils.jwt_utils import create_token
from app.extensions import db
# app/services/auth_service.py
from app.models.userModels import User
from app.extensions import db
from app.utils.jwt_utils import create_token

# 白名单路径
WHITELIST = [
    "/login", "/register", "/static", "/reset",  # 放在前面
    "/api/feed/search", 
    "/api/feed/tags/hot", "/api/feed/post/<int:post_id>",
    "/api/feed/topic/<int:topic_id>", "/api/ask"
]

# auth_service.py 中的 auth_middleware
def auth_middleware():
    """ 鉴权中间件 """
    path = request.path
    print(f"auth_middleware: path={path}")  # 添加这行
    if request.method == 'OPTIONS': return None
    
    # 白名单放行
    for w in WHITELIST:
        if path.startswith(w):
            return None

    token = request.headers.get('token')
    print(f"DEBUG: 请求路径 {path} - token: {token[:20] if token else 'None'}")  # 调试
    
    if not token:
        return jsonify({"code": 0, "msg": "未登录"}), 401

    payload = parse_token(token)
    print(f"DEBUG: token解析结果: {payload}")  # 调试
    
    if not payload:
        return jsonify({"code": 0, "msg": "Token失效"}), 401
    
    # 存入 Flask 全局变量
    g.user_id = payload.get('id')
    print(f"DEBUG: 设置 g.user_id = {g.user_id}")  # 调试

class AuthService:
    @staticmethod
    def login(username, password):
        user = User.query.filter_by(username=username, password=password).first()
        if not user: return None
        token = create_token(user.id)
        return {
            "id": user.id, "username": user.username, "name": user.name,
            "phone": user.phone, "avatar": user.avatar, "token": token
        }    
    @staticmethod
    def register(data):
        # 检查唯一性
        if User.query.filter_by(username=data['username']).first():
            raise Exception("用户名已存在")
        if User.query.filter_by(email=data['email']).first():
            raise Exception("邮箱已被注册")
        if User.query.filter_by(phone=data['phone']).first():
            raise Exception("手机号已被注册")

        user = User(
            username=data['username'],
            password=data['password'],  # 建议后续加密
            email=data['email'],
            phone=data['phone'],
            name=data['name'],
            avatar=data.get('avatar'),
            location=data['location'],
            role=data['role'],
            company=data['company'],
            education=data['education'],
            wechat=data['wechat'],
            website=data.get('website'),
            github=data.get('github'),
            introduction=data.get('introduction')
        )
        db.session.add(user)
        db.session.commit()

        token = create_token(user.id)
        return {
            "id": user.id,
            "username": user.username,
            "name": user.name,
            "phone": user.phone,
            "avatar": user.avatar,
            "token": token
        }

    @staticmethod
    def reset(data):
        new_pwd = data.get('new_password')
        phone = data.get('phone')
        identifier = data.get('identifier')
        code = data.get('code')
        username = data.get('username')

        # 模式：通过验证码重置（忘记密码）
        if code:
            # 需要用户名和联系方式
            if not username or not identifier:
                raise Exception("用户名和联系方式不能为空")

            # 查询用户名与手机号/邮箱匹配的用户
            user = User.query.filter(
                User.username == username,
                (User.phone == identifier) | (User.email == identifier)
            ).first()
            if not user:
                raise Exception("用户名与联系方式不匹配或用户不存在")

            # 更新密码
            user.password = new_pwd
            db.session.commit()
            return 1

        # 原有逻辑：通过手机号重置（需用户名和手机号匹配）
        if phone:
            identifier = data.get('identifier')  # 用户名
            user = User.query.filter_by(username=identifier, phone=phone).first()
            if not user:
                return 0
            user.password = new_pwd
            db.session.commit()
            return 1

        # 原有逻辑：通过旧密码修改
        else:
            uid = data.get('id')
            old_pwd = data.get('old_password')
            if not uid or not old_pwd:
                raise Exception("参数缺失：ID或旧密码为空")
            user = User.query.get(uid)
            if not user:
                return 0
            if user.password != old_pwd:
                raise Exception("旧密码错误")
            user.password = new_pwd
            db.session.commit()
            return 1