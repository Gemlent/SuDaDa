import request from '@/utils/request'  // 注意导入默认的 request 实例

export function askQuestion(messages) {
  return request({
    url: '/ask',               // 去掉 /api 前缀，baseURL 会自动添加
    method: 'post',
    data: { messages }         // 正确的参数格式
  })
}