from marshmallow import Schema, fields, EXCLUDE # 引入 EXCLUDE

# 1. 修改 TopicRequestSchema
class TopicRequestSchema(Schema):
    class Meta:
        unknown = EXCLUDE  # 【关键修改】忽略前端传来的多余字段(如 content)

    user_id = fields.Int(data_key="userId", required=True)
    author_name = fields.Str(data_key="authorName")
    title = fields.Str(required=True)
    summary = fields.Str()
    # 如果你想把前端传的 content 当作 summary 存，可以解开下面这行
    # content = fields.Str() 

class PostRequestSchema(Schema):
    class Meta:
        unknown = EXCLUDE # 建议给 Post 也加上

    user_id = fields.Int(data_key="userId", required=True)
    author_name = fields.Str(data_key="authorName")
    title = fields.Str(required=True)
    content = fields.Str(required=True)
    summary = fields.Str()
    tags = fields.Str()

class InteractionRequestSchema(Schema):
    class Meta:
        unknown = EXCLUDE
    user_id = fields.Int(data_key="userId", required=True)
    entity_id = fields.Int(data_key="entityId", required=True)
    entity_type = fields.Int(data_key="entityType")

class UserUpdateRequestSchema(Schema):
    class Meta:
        unknown = EXCLUDE
    
    name = fields.Str()
    avatar = fields.Str()
    introduction = fields.Str()
    phone = fields.Str()
    email = fields.Str()
    # 新增字段
    location = fields.Str()
    role = fields.Str()
    company = fields.Str()
    education = fields.Str()
    website = fields.Str()
    github = fields.Str()
    wechat = fields.Str()

# 【新增】修改密码的参数校验
class PasswordUpdateSchema(Schema):
    class Meta:
        unknown = EXCLUDE
        
    # data_key="oldPassword" 表示前端传的是驼峰，load后变成 old_password
    old_password = fields.Str(data_key="oldPassword", required=True)
    new_password = fields.Str(data_key="newPassword", required=True)

class RegisterSchema(Schema):
    class Meta:
        unknown = EXCLUDE
    username = fields.Str(required=True)
    password = fields.Str(required=True)
    email = fields.Email(required=True)
    phone = fields.Str(required=True)
    name = fields.Str(required=True)
    avatar = fields.Url(allow_none=True, load_default=None)
    location = fields.Str(required=True)
    role = fields.Str(required=True)
    company = fields.Str(required=True)
    education = fields.Str(required=True)
    wechat = fields.Str(required=True)
    website = fields.Str(allow_none=True, load_default=None)
    github = fields.Str(allow_none=True, load_default=None)
    introduction = fields.Str(allow_none=True, load_default=None)

class ResetDTOSchema(Schema):
    class Meta:
        unknown = EXCLUDE
        
    id = fields.Int(required=False, load_default=None)
    old_password = fields.Str(data_key="oldPassword", required=False, load_default=None)
    new_password = fields.Str(data_key="newPassword", required=True)
    phone = fields.Str(required=False, load_default=None)
    identifier = fields.Str(required=False, load_default=None)
    code = fields.Str(required=False, load_default=None)
    username = fields.Str(required=False, load_default=None)   # 新增