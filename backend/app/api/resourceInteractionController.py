from flask import Blueprint, request
from app.services.resourceInteractionService import ResourceInteractionService
from app.utils.result import Result
from app.utils.context import get_current_user_id

resource_interaction_bp = Blueprint('resource_interaction', __name__, url_prefix='/resource/interaction')

@resource_interaction_bp.route('/comment', methods=['POST'])
def add_comment():
    data = request.get_json()
    user_id = get_current_user_id()
    if not user_id:
        return Result.error('请先登录')
    resource_id = data.get('resourceId')
    content = data.get('content')
    if not resource_id or not content:
        return Result.error('参数不完整')
    comment = ResourceInteractionService.add_comment(resource_id, user_id, content)
    return Result.success({"id": comment.id})

@resource_interaction_bp.route('/comment/<int:resource_id>', methods=['GET'])
def get_comments(resource_id):
    user_id = get_current_user_id()  # 可能为 None
    page = int(request.args.get('page', 1))
    size = int(request.args.get('size', 20))
    result = ResourceInteractionService.get_comments(resource_id, user_id, page, size)
    return Result.success(result)

@resource_interaction_bp.route('/comment/<int:comment_id>', methods=['DELETE'])
def delete_comment(comment_id):
    user_id = get_current_user_id()
    if not user_id:
        return Result.error('请先登录')
    success = ResourceInteractionService.delete_comment(comment_id, user_id)
    if success:
        return Result.success('删除成功')
    else:
        return Result.error('删除失败或无权限')

@resource_interaction_bp.route('/comment/like', methods=['POST'])
def like_comment():
    data = request.get_json()
    user_id = get_current_user_id()
    comment_id = data.get('commentId')
    if not user_id or not comment_id:
        return Result.error('参数不完整')
    result = ResourceInteractionService.toggle_comment_like(comment_id, user_id)
    return Result.success(result)