import axios from 'axios'
import { ElMessage } from 'element-plus'

const api = axios.create({
  baseURL: '/api/v1',
  timeout: 30000,
})

// 请求拦截：自动加 Token
api.interceptors.request.use(config => {
  const token = localStorage.getItem('token')
  if (token) {
    config.headers.Authorization = `Bearer ${token}`
  }
  return config
})

// 响应拦截：统一错误处理
api.interceptors.response.use(
  response => response.data,
  error => {
    const msg = error.response?.data?.detail || '请求失败'
    if (error.response?.status === 401) {
      localStorage.removeItem('token')
      window.location.href = '/login'
    } else {
      ElMessage.error(msg)
    }
    return Promise.reject(error)
  }
)

// 认证
export const authApi = {
  login: (data) => api.post('/auth/login', data),
  register: (data) => api.post('/auth/register', data),
  getMe: () => api.get('/auth/me'),
}

// 知识
export const knowledgeApi = {
  list: (params) => api.get('/knowledge/', { params }),
  get: (id) => api.get(`/knowledge/${id}`),
  create: (data) => api.post('/knowledge/', data),
  update: (id, data) => api.put(`/knowledge/${id}`, data),
  delete: (id) => api.delete(`/knowledge/${id}`),
  review: (id, data) => api.post(`/knowledge/${id}/review`, data),
}

// 检索
export const searchApi = {
  search: (data) => api.post('/search/', data),
}

// 上传
export const uploadApi = {
  uploadFile: (formData) => api.post('/upload/file', formData, {
    headers: { 'Content-Type': 'multipart/form-data' },
    timeout: 120000,
  }),
  classifyPreview: (formData) => api.post('/upload/classify-preview', formData, {
    headers: { 'Content-Type': 'multipart/form-data' },
  }),
}

// 统计
export const statsApi = {
  getStats: () => api.get('/stats/'),
}

// 用户
export const userApi = {
  list: () => api.get('/users/'),
  update: (id, data) => api.put(`/users/${id}`, data),
}

// 项目
export const projectApi = {
  list: () => api.get('/projects/'),
  create: (data) => api.post('/projects/', data),
  update: (id, data) => api.put(`/projects/${id}`, data),
  delete: (id) => api.delete(`/projects/${id}`),
  assign: (data) => api.post('/projects/assign', data),
}

export default api
