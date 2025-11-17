import axios from 'axios';

const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000/api';

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Request interceptor to add token
api.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem('token');
    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
    }
    return config;
  },
  (error) => {
    return Promise.reject(error);
  }
);

// Response interceptor for error handling
api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      localStorage.removeItem('token');
      localStorage.removeItem('user');
      window.location.href = '/login';
    }
    return Promise.reject(error);
  }
);

// Authentication API
export const authAPI = {
  login: (credentials) => api.post('/auth/login/', credentials),
  register: (userData) => api.post('/auth/register/', userData),
  getCurrentUser: () => api.get('/auth/me/'),
};

// Dashboard API
export const dashboardAPI = {
  getStats: () => api.get('/dashboard/stats/'),
  getProjectProgress: () => api.get('/dashboard/project-progress/'),
};

// Users API
export const usersAPI = {
  getAll: (params) => api.get('/users/', { params }),
  getById: (id) => api.get(`/users/${id}/`),
  create: (data) => api.post('/users/', data),
  update: (id, data) => api.patch(`/users/${id}/`, data),
  delete: (id) => api.delete(`/users/${id}/`),
  getContribution: (id) => api.get(`/users/${id}/contribution_summary/`),
};

// Teams API
export const teamsAPI = {
  getAll: (params) => api.get('/teams/', { params }),
  getById: (id) => api.get(`/teams/${id}/`),
  create: (data) => api.post('/teams/', data),
  update: (id, data) => api.patch(`/teams/${id}/`, data),
  delete: (id) => api.delete(`/teams/${id}/`),
};

// Projects API
export const projectsAPI = {
  getAll: (params) => api.get('/projects/', { params }),
  getById: (id) => api.get(`/projects/${id}/`),
  create: (data) => api.post('/projects/', data),
  update: (id, data) => api.patch(`/projects/${id}/`, data),
  delete: (id) => api.delete(`/projects/${id}/`),
  getDetailedStats: (id) => api.get(`/projects/${id}/detailed_stats/`),
};

// BRD Points API
export const brdAPI = {
  getAll: (params) => api.get('/brd-points/', { params }),
  getById: (id) => api.get(`/brd-points/${id}/`),
  create: (data) => api.post('/brd-points/', data),
  update: (id, data) => api.patch(`/brd-points/${id}/`, data),
  delete: (id) => api.delete(`/brd-points/${id}/`),
  markCompleted: (id) => api.post(`/brd-points/${id}/mark_completed/`),
};

// Tasks API
export const tasksAPI = {
  getAll: (params) => api.get('/tasks/', { params }),
  getById: (id) => api.get(`/tasks/${id}/`),
  create: (data) => api.post('/tasks/', data),
  update: (id, data) => api.patch(`/tasks/${id}/`, data),
  delete: (id) => api.delete(`/tasks/${id}/`),
  updateStatus: (id, status) => api.post(`/tasks/${id}/update_status/`, { status }),
};

// Performance API
export const performanceAPI = {
  getAll: (params) => api.get('/performance/', { params }),
  getById: (id) => api.get(`/performance/${id}/`),
  create: (data) => api.post('/performance/', data),
  update: (id, data) => api.patch(`/performance/${id}/`, data),
  delete: (id) => api.delete(`/performance/${id}/`),
};

// Project Assignments API
export const assignmentsAPI = {
  getAll: (params) => api.get('/project-assignments/', { params }),
  create: (data) => api.post('/project-assignments/', data),
  delete: (id) => api.delete(`/project-assignments/${id}/`),
};

// Comments API
export const commentsAPI = {
  getAll: (params) => api.get('/comments/', { params }),
  create: (data) => api.post('/comments/', data),
  delete: (id) => api.delete(`/comments/${id}/`),
};

// Activity Logs API
export const activityAPI = {
  getAll: (params) => api.get('/activity-logs/', { params }),
};

export default api;
