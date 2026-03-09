from flask import Blueprint, request
import requests
# 根据你的实际Result工具类路径导入
from app.utils.result import Result
from app.services.askAiService import AskAiService

# 创建蓝图
ai_bp = Blueprint('ai', __name__)

# 实例化Service（可以放在函数内，或使用依赖注入）
ask_service = AskAiService()

# app/api/askAi.py
@ai_bp.route('/ask', methods=['POST'])
def ask_ai():
    data = request.get_json()
    messages = data.get('messages')          # 改为接收 messages
    if not messages or not isinstance(messages, list):
        return Result.error(msg='消息列表不能为空', code=400)

    try:
        answer = ask_service.ask(messages)   # 传递 messages
        return Result.success(data={'answer': answer})
    except ValueError as e:
        print("配置错误:", e)
        return Result.error(msg=str(e), code=500)
    except requests.exceptions.RequestException as e:
        print(f"请求阿里云API失败: {e}")
        return Result.error(msg='AI服务暂时不可用，请稍后重试')
    except Exception as e:
        print(f"未知错误: {e}")
        return Result.error(msg='服务内部错误')