import axios from 'axios';

const api = axios.create({
  baseURL: 'http://127.0.0.1:8000',
  headers: { 'Content-Type': 'application/json' }
});

export const emailsApi = {
  getThreads: (userId: string) => api.get(`/emails/threads?user_id=${userId}`),
  getThread: (threadId: string) => api.get(`/emails/threads/${threadId}`),
  processThread: (threadId: string, userId: string) =>
    api.post(`/emails/threads/${threadId}/process?user_id=${userId}`),
  createThread: (data: any) => api.post('/emails/threads', data),
};

export const tasksApi = {
  getTasks: (userId: string, status?: string) =>
    api.get(`/tasks/?user_id=${userId}${status ? `&status=${status}` : ''}`),
  updateTask: (taskId: string, data: any) => api.patch(`/tasks/${taskId}`, data),
  deleteTask: (taskId: string) => api.delete(`/tasks/${taskId}`),
};

export const searchApi = {
  search: (query: string, userId: string) =>
    api.get(`/search/?query=${encodeURIComponent(query)}&user_id=${userId}`),
};

export default api;
