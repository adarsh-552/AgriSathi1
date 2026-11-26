import { apiClient } from './client';

export const authApi = {
  register: (payload) => apiClient.post('/auth/register', payload).then((r) => r.data),
  login: (payload) => apiClient.post('/auth/login', payload).then((r) => r.data),
  refresh: () => apiClient.post('/auth/refresh').then((r) => r.data),
  logout: () => apiClient.post('/auth/logout').then((r) => r.data),
  me: () => apiClient.get('/auth/me').then((r) => r.data),
};

export const userApi = {
  getProfile: () => apiClient.get('/users/profile').then((r) => r.data),
  updateProfile: (payload) => apiClient.patch('/users/profile', payload).then((r) => r.data),
};

export const cropsApi = {
  listCatalogue: (params) => apiClient.get('/crops', { params }).then((r) => r.data),
  getCrop: (id) => apiClient.get(`/crops/${id}`).then((r) => r.data),
};

export const lifecycleApi = {
  getDashboard: () => apiClient.get('/lifecycle/dashboard').then((r) => r.data),
  listMyCrops: () => apiClient.get('/lifecycle/crops').then((r) => r.data),
  enrollCrop: (payload) => apiClient.post('/lifecycle/crops', payload).then((r) => r.data),
  updateCropStatus: (id, payload) => apiClient.patch(`/lifecycle/crops/${id}`, payload).then((r) => r.data),
  updateTask: (taskId, payload) => apiClient.patch(`/lifecycle/tasks/${taskId}`, payload).then((r) => r.data),
};

export const marketsApi = {
  listMarkets: (params) => apiClient.get('/markets', { params }).then((r) => r.data),
  listCommodities: () => apiClient.get('/markets/commodities').then((r) => r.data),
  listPrices: (params) => apiClient.get('/markets/prices', { params }).then((r) => r.data),
  getTrends: (params) => apiClient.get('/markets/trends', { params }).then((r) => r.data),
  compareMarkets: (commodityId) =>
    apiClient.get('/markets/compare', { params: { commodity_id: commodityId } }).then((r) => r.data),
  listAlerts: () => apiClient.get('/markets/alerts').then((r) => r.data),
  createAlert: (payload) => apiClient.post('/markets/alerts', payload).then((r) => r.data),
  deleteAlert: (id) => apiClient.delete(`/markets/alerts/${id}`).then((r) => r.data),
};

export const schemesApi = {
  listSchemes: (params) => apiClient.get('/schemes', { params }).then((r) => r.data),
  checkEligibility: (payload) =>
    apiClient.post('/schemes/eligibility-check', payload).then((r) => r.data),
  listMyApplications: () => apiClient.get('/schemes/applications/me').then((r) => r.data),
  trackApplication: (schemeId, payload) =>
    apiClient.post(`/schemes/${schemeId}/apply`, payload).then((r) => r.data),
};

export const knowledgeApi = {
  listCategories: () => apiClient.get('/knowledge/categories').then((r) => r.data),
  listArticles: (params) => apiClient.get('/knowledge/articles', { params }).then((r) => r.data),
  listEditorialArticles: (params) =>
    apiClient.get('/knowledge/articles/editorial', { params }).then((r) => r.data),
  createArticle: (payload) => apiClient.post('/knowledge/articles', payload).then((r) => r.data),
  updateStatus: (id, status) =>
    apiClient.patch(`/knowledge/articles/${id}/status`, { status }).then((r) => r.data),
};

export const questionsApi = {
  listQuestions: (params) => apiClient.get('/questions', { params }).then((r) => r.data),
  createQuestion: (payload) => apiClient.post('/questions', payload).then((r) => r.data),
  postAnswer: (id, answer_text) =>
    apiClient.post(`/questions/${id}/answers`, { answer_text }).then((r) => r.data),
  postComment: (id, comment_text) =>
    apiClient.post(`/questions/${id}/comments`, { comment_text }).then((r) => r.data),
  updateStatus: (id, status) =>
    apiClient.patch(`/questions/${id}/status`, { status }).then((r) => r.data),
};

export const notificationsApi = {
  list: () => apiClient.get('/notifications').then((r) => r.data),
  markRead: (id) => apiClient.patch(`/notifications/${id}/read`).then((r) => r.data),
  markAllRead: () => apiClient.post('/notifications/read-all').then((r) => r.data),
};

export const adminApi = {
  getStats: () => apiClient.get('/admin/stats').then((r) => r.data),
  listUsers: (params) => apiClient.get('/admin/users', { params }).then((r) => r.data),
  updateUser: (id, payload) => apiClient.patch(`/admin/users/${id}`, payload).then((r) => r.data),
  createCropTemplate: (payload) => apiClient.post('/admin/crop-templates', payload).then((r) => r.data),
  createScheme: (payload) => apiClient.post('/admin/schemes', payload).then((r) => r.data),
  triggerMarketSync: () => apiClient.post('/admin/markets/sync').then((r) => r.data),
  listSyncLogs: () => apiClient.get('/admin/sync-logs').then((r) => r.data),
  listAuditLogs: () => apiClient.get('/admin/audit-logs').then((r) => r.data),
};
