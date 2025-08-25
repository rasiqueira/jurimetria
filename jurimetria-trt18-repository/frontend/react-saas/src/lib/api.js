import axios from 'axios';

// Configuração base da API
const API_BASE_URL = 'https://8001-ikxmbf3ncmlp3npswjuzy-99b565e5.manusvm.computer/api';

// Criar instância do axios
const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Interceptor para adicionar token de autenticação
api.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem('access_token');
    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
    }
    return config;
  },
  (error) => {
    return Promise.reject(error);
  }
);

// Interceptor para lidar com respostas e erros
api.interceptors.response.use(
  (response) => response,
  async (error) => {
    const originalRequest = error.config;

    // Se o token expirou, tentar renovar
    if (error.response?.status === 401 && !originalRequest._retry) {
      originalRequest._retry = true;

      try {
        const refreshToken = localStorage.getItem('refresh_token');
        if (refreshToken) {
          const response = await axios.post(`${API_BASE_URL}/auth/refresh`, {
            refresh_token: refreshToken,
          });

          const { access_token, refresh_token: newRefreshToken } = response.data;
          localStorage.setItem('access_token', access_token);
          localStorage.setItem('refresh_token', newRefreshToken);

          // Repetir a requisição original com o novo token
          originalRequest.headers.Authorization = `Bearer ${access_token}`;
          return api(originalRequest);
        }
      } catch (refreshError) {
        // Se não conseguir renovar, fazer logout
        localStorage.removeItem('access_token');
        localStorage.removeItem('refresh_token');
        window.location.href = '/login';
      }
    }

    return Promise.reject(error);
  }
);

// Funções da API

// Autenticação
export const authAPI = {
  login: (credentials) => api.post('/auth/login', credentials),
  register: (userData) => api.post('/auth/register', userData),
  logout: () => api.post('/auth/logout'),
  getMe: () => api.get('/auth/me'),
  changePassword: (data) => api.post('/auth/change-password', data),
};

// Empresas
export const empresasAPI = {
  list: (params) => api.get('/empresas/', { params }),
  get: (id) => api.get(`/empresas/${id}`),
  create: (data) => api.post('/empresas/', data),
  update: (id, data) => api.put(`/empresas/${id}`, data),
  delete: (id) => api.delete(`/empresas/${id}`),
  getStats: (id) => api.get(`/empresas/${id}/stats`),
};

// Planos
export const planosAPI = {
  list: (params) => api.get('/empresas/planos/', { params }),
  create: (data) => api.post('/empresas/planos/', data),
  update: (id, data) => api.put(`/empresas/planos/${id}`, data),
};

// Processos
export const processosAPI = {
  list: (params) => api.get('/processos/', { params }),
  get: (id) => api.get(`/processos/${id}`),
  create: (data) => api.post('/processos/', data),
  update: (id, data) => api.put(`/processos/${id}`, data),
  delete: (id) => api.delete(`/processos/${id}`),
  predict: (id) => api.post(`/processos/${id}/predict`),
  getDashboardStats: () => api.get('/processos/stats/dashboard'),
};

// Utilitários
export const utilsAPI = {
  health: () => api.get('/health'),
  info: () => api.get('/info'),
};

export default api;

