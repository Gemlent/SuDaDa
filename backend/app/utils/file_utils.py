import os
import uuid
from flask import current_app
from werkzeug.utils import secure_filename

# 允许的文件类型扩展名映射
ALLOWED_EXTENSIONS = {
    'pdf': ['pdf'],
    'doc': ['doc', 'docx'],
    'docx': ['doc', 'docx'],
    'ppt': ['ppt', 'pptx'],
    'pptx': ['ppt', 'pptx'],
    'zip': ['zip', 'rar', '7z', 'tar', 'gz'],
    'other': []  # 其他类型不做限制，但会通过后缀判断
}

def validate_file_type(file, file_type):
    """
    校验文件扩展名是否与所选资源类型匹配
    :param file: FileStorage 对象
    :param file_type: 用户选择的资源类型（如 'pdf', 'doc', 'other' 等）
    :return: True/False
    """
    if file_type == 'other':
        # 其他类型允许任意文件
        return True
    allowed = ALLOWED_EXTENSIONS.get(file_type, [])
    if not allowed:
        return False
    # 获取文件扩展名（不含点，小写）
    ext = os.path.splitext(file.filename)[1].lower().lstrip('.')
    return ext in allowed

def save_upload_file(file, sub_dir=''):
    """
    保存上传文件到本地，返回可访问的 URL 和绝对路径
    :param file: FileStorage 对象
    :param sub_dir: 子目录，如 '11'（用户ID）
    :return: (访问URL, 文件绝对路径)
    """
    upload_folder = current_app.config['UPLOAD_FOLDER']
    base_url = current_app.config['BASE_URL']
    
    # 生成安全的文件名
    original_filename = secure_filename(file.filename)
    # 生成唯一文件名避免覆盖
    ext = os.path.splitext(original_filename)[1]
    new_filename = f"{uuid.uuid4().hex}{ext}"
    
    # 构建保存路径
    save_dir = os.path.join(upload_folder, sub_dir)
    os.makedirs(save_dir, exist_ok=True)
    save_path = os.path.join(save_dir, new_filename)
    
    # 保存文件
    file.save(save_path)
    
    # 返回可访问的 URL（相对于静态文件目录）
    url = f"/static/uploads/{sub_dir}/{new_filename}"
    return url, save_path