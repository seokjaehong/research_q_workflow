import axios from 'axios';

// API 기본 설정
const API_BASE_URL = 'http://127.0.0.1:8001/api';

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

// 응답 인터셉터 - 에러 처리
api.interceptors.response.use(
  (response) => response,
  (error) => {
    console.error('API Error:', error);
    return Promise.reject(error);
  }
);

// Workflow API
export const workflowAPI = {
  // 모든 워크플로우 조회
  getAll: () => api.get('/workflows/'),
  
  // 특정 워크플로우 조회
  get: (id) => api.get(`/workflows/${id}/`),
  
  // 워크플로우 생성
  create: (data) => api.post('/workflows/', data),
  
  // 워크플로우 수정
  update: (id, data) => api.put(`/workflows/${id}/`, data),
  
  // 워크플로우 삭제
  delete: (id) => api.delete(`/workflows/${id}/`),
};

// QuestionNode API  
export const nodeAPI = {
  getAll: () => api.get('/nodes/'),
  get: (id) => api.get(`/nodes/${id}/`),
  create: (data) => api.post('/nodes/', data),
  update: (id, data) => api.put(`/nodes/${id}/`, data),
  delete: (id) => api.delete(`/nodes/${id}/`),
};

// Option API
export const optionAPI = {
  getAll: () => api.get('/options/'),
  get: (id) => api.get(`/options/${id}/`),
  create: (data) => api.post('/options/', data),
  update: (id, data) => api.put(`/options/${id}/`, data),
  delete: (id) => api.delete(`/options/${id}/`),
};

// Export API
export const exportAPI = {
  getAll: () => api.get('/exports/'),
  get: (id) => api.get(`/exports/${id}/`),
};

export default api;