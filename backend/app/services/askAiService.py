import os
import requests
from dotenv import load_dotenv

load_dotenv()

class AskAiService:
    def __init__(self):
        self.api_key = os.getenv('DASHSCOPE_API_KEY')
        self.model = os.getenv('MODEL_NAME', 'qwen-max')
        self.url = "https://dashscope.aliyuncs.com/compatible-mode/v1/chat/completions"
        self.headers = {
            'Authorization': f'Bearer {self.api_key}',
            'Content-Type': 'application/json'
        }
      
    # app/services/askAiService.py
    def ask(self, messages: list) -> str:
        """
        调用阿里云大模型，返回回答内容
        :param messages: 对话历史列表，格式为 [{"role": "user", "content": "..."}, ...]
        :return: 模型回答
        """
        if not self.api_key:
            raise ValueError("DASHSCOPE_API_KEY 未设置")

        payload = {
            'model': self.model,
            'messages': messages,          # 直接使用传入的 messages
            'temperature': 0.8,
            'max_tokens': 1500
        }
        try:
            response = requests.post(self.url, headers=self.headers, json=payload, timeout=30)
            response.raise_for_status()
            result = response.json()
            answer = result['choices'][0]['message']['content']
            return answer
        except requests.exceptions.RequestException as e:
            print(f"请求阿里云API失败: {e}")
            if e.response is not None:
                print(f"响应状态码: {e.response.status_code}")
                print(f"响应内容: {e.response.text}")
            raise
        except (KeyError, IndexError) as e:
            print(f"解析响应失败: {e}")
            raise ValueError("AI服务返回格式异常") from e