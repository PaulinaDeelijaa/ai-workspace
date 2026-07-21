import axios from 'axios'
import type { User, Organization, Workspace, Project, Task, Board, Conversation, Message, DashboardOverview, PaginatedResponse } from '@/types'

const api = axios.create({
  baseURL: '/api/v1',
  withCredentials: true,
})

api.interceptors.request.use((config) => {
  const token = localStorage.getItem('access_token')
  if (token) {
    config.headers.Authorization = `Bearer ${token}`
  }
  return config
})

api.interceptors.response.use(
  (response) => response,
  async (error) => {
    if (error.response?.status === 401) {
      localStorage.removeItem('access_token')
      localStorage.removeItem('auth-storage')
      if (!window.location.pathname.startsWith('/login')) {
        window.location.href = '/login'
      }
    }
    return Promise.reject(error)
  }
)

export const authApi = {
  register: (data: { email: string; password: string; full_name: string }) =>
    api.post<{ access_token: string; user: User }>('/auth/register', data),
  login: (data: { email: string; password: string }) =>
    api.post<{ access_token: string; user: User }>('/auth/login', data),
  logout: () => api.post('/auth/logout'),
  me: () => api.get<User>('/auth/me'),
  forgotPassword: (email: string) => api.post('/auth/forgot-password', { email }),
  resetPassword: (token: string, new_password: string) =>
    api.post('/auth/reset-password', { token, new_password }),
}

export const orgApi = {
  list: () => api.get<Organization[]>('/organizations'),
  create: (data: { name: string; description?: string }) =>
    api.post<Organization>('/organizations', data),
  update: (id: string, data: Partial<Organization>) =>
    api.patch<Organization>(`/organizations/${id}`, data),
  delete: (id: string) => api.delete(`/organizations/${id}`),
}

export const workspaceApi = {
  list: (organizationId?: string) =>
    api.get<Workspace[]>('/workspaces', { params: { organization_id: organizationId } }),
  create: (data: { name: string; organization_id: string; description?: string }) =>
    api.post<Workspace>('/workspaces', data),
  update: (id: string, data: Partial<Workspace>) =>
    api.patch<Workspace>(`/workspaces/${id}`, data),
  delete: (id: string) => api.delete(`/workspaces/${id}`),
}

export const projectApi = {
  list: (params?: { workspace_id?: string; search?: string; page?: number }) =>
    api.get<PaginatedResponse<Project>>('/projects', { params }),
  create: (data: { name: string; workspace_id: string; description?: string }) =>
    api.post<Project>('/projects', data),
  get: (id: string) => api.get<Project>(`/projects/${id}`),
  update: (id: string, data: Partial<Project>) =>
    api.patch<Project>(`/projects/${id}`, data),
  delete: (id: string) => api.delete(`/projects/${id}`),
}

export const boardApi = {
  get: (id: string) => api.get<Board>(`/boards/${id}`),
  createColumn: (data: { name: string; board_id: string }) =>
    api.post('/columns', data),
  reorderColumns: (data: { board_id: string; column_ids: string[] }) =>
    api.post('/columns/reorder', data),
}

export const taskApi = {
  list: (projectId: string) =>
    api.get<PaginatedResponse<Task>>('/tasks', { params: { project_id: projectId } }),
  create: (data: Partial<Task> & { title: string; project_id: string }) =>
    api.post<Task>('/tasks', data),
  update: (id: string, data: Partial<Task>) =>
    api.patch<Task>(`/tasks/${id}`, data),
  delete: (id: string) => api.delete(`/tasks/${id}`),
  move: (id: string, data: { column_id: string; position: number }) =>
    api.post<Task>(`/tasks/${id}/move`, data),
  addComment: (id: string, content: string) =>
    api.post(`/tasks/${id}/comments`, { content }),
}

export const aiApi = {
  chat: (message: string, conversationId?: string) =>
    api.post('/ai/chat/sync', { message, conversation_id: conversationId }),
  conversations: () => api.get<Conversation[]>('/ai/conversations'),
  messages: (conversationId: string) =>
    api.get<Message[]>(`/ai/conversations/${conversationId}/messages`),
  uploadDocument: (projectId: string, file: File) => {
    const form = new FormData()
    form.append('file', file)
    return api.post('/ai/documents/upload', form, {
      params: { project_id: projectId },
      headers: { 'Content-Type': 'multipart/form-data' },
    })
  },
  documentChat: (projectId: string, message: string) =>
    api.post('/ai/document-chat', { project_id: projectId, message }),
}

export const dashboardApi = {
  overview: (workspaceId?: string) =>
    api.get<DashboardOverview>('/dashboard/overview', { params: { workspace_id: workspaceId } }),
  activity: (workspaceId?: string) =>
    api.get('/dashboard/activity', { params: { workspace_id: workspaceId } }),
}

export const adminApi = {
  users: (params?: { page?: number; search?: string }) =>
    api.get('/admin/users', { params }),
  updateUser: (id: string, data: Record<string, boolean>) =>
    api.patch(`/admin/users/${id}`, data),
  organizations: () => api.get('/admin/organizations'),
  aiUsage: () => api.get('/admin/ai-usage'),
}

export default api
