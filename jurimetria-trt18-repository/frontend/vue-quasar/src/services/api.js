import axios from 'axios'

// Configuração base da API
const API_BASE_URL = 'http://localhost:8000'

const api = axios.create({
  baseURL: API_BASE_URL,
  timeout: 30000,
  headers: {
    'Content-Type': 'application/json'
  }
})

// Interceptor para tratamento de erros
api.interceptors.response.use(
  response => response,
  error => {
    console.error('Erro na API:', error)
    return Promise.reject(error)
  }
)

export const jurimetriaAPI = {
  // Health check
  async healthCheck() {
    const response = await api.get('/health')
    return response.data
  },

  // Predição individual
  async predict(casoData) {
    const response = await api.post('/api/predict', casoData)
    return response.data
  },

  // Predição em lote
  async batchPredict(casos) {
    const response = await api.post('/api/batch-predict', { casos })
    return response.data
  },

  // Estatísticas gerais
  async getStatistics() {
    const response = await api.get('/api/statistics')
    return response.data
  },

  // Opções para formulários
  async getOptions() {
    const response = await api.get('/api/options')
    return response.data
  },

  // Analytics e tendências
  async getTrends() {
    const response = await api.get('/api/analytics/trends')
    return response.data
  },

  // Avaliação de risco
  async getRiskAssessment(params) {
    const response = await api.get('/api/simulation/risk-assessment', { params })
    return response.data
  }
}

export default api

