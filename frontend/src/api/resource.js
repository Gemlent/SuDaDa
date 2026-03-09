import request from "@/utils/request";

export const listApi = (data) => request.post('/resource/list', data)

export const previewApi = (id) => request.post(`/resource/preview/${id}`)

export const downloadApi = (id) => request.post(`/resource/download/${id}`)

export const likeApi = (id) => request.post(`/resource/like/${id}`)

export const unlikeApi = (id) => request.post(`/resource/unlike/${id}`)

export const favoriteApi = (id) => request.post(`/resource/favorite/${id}`)

export const unfavoriteApi = (id) => request.post(`/resource/unfavorite/${id}`)

export const aiSummaryApi = (data) => request.post('/resource/ai/summary', data)

export const aiPlanApi = (data) => request.post('/resource/ai/plan', data)

export const createFileApi = (formData) => request.post('/resource/createFile', formData)

export const createLinkApi = (data) => request.post('/resource/createLink', data)

export const tagListApi = (data) => request.post('/resource/tags', data)

export const deleteResourceApi = (id) => request.delete(`/resource/${id}`);

// 获取资源详情
export const getResourceDetail = (id) => request.get(`/resource/detail/${id}`)

// 添加评论
export const addResourceComment = (data) => request.post('/resource/interaction/comment', data)

// 获取评论列表（支持分页）
export const getResourceComments = (resourceId, params = {}) => {
  return request({
    url: `/resource/interaction/comment/${resourceId}`,
    method: 'get',
    params
  })
}

// 删除评论
export const deleteResourceComment = (commentId) => request.delete(`/resource/interaction/comment/${commentId}`)

// 评论点赞/取消点赞（如果后端实现了）
export const likeResourceComment = (data) => request.post('/resource/interaction/comment/like', data)
