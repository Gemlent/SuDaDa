import request from '@/utils/request'

// 获取个人信息
export function getUserInfo() {
  return request({
    url: '/api/user/info',
    method: 'get'
  })
}

// 修改个人信息
export function updateUserInfo(data) {
  return request({
    url: '/api/user/update',
    method: 'put',
    data
  })
}

// 【关键】修改密码接口
export function updatePassword(data) {
  return request({
    url: '/api/user/password', 
    method: 'put',
    data // data 包含 oldPassword, newPassword
  })
}