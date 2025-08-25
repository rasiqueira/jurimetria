import { defineStore } from 'pinia'
import { jurimetriaAPI } from '../services/api'

export const useJurimetriaStore = defineStore('jurimetria', {
  state: () => ({
    statistics: null,
    options: null,
    trends: null,
    loading: false,
    error: null,
    lastPrediction: null,
    predictionHistory: []
  }),

  getters: {
    isLoading: (state) => state.loading,
    hasError: (state) => !!state.error,
    getStatistics: (state) => state.statistics,
    getOptions: (state) => state.options,
    getTrends: (state) => state.trends,
    getLastPrediction: (state) => state.lastPrediction,
    getPredictionHistory: (state) => state.predictionHistory
  },

  actions: {
    setLoading(loading) {
      this.loading = loading
    },

    setError(error) {
      this.error = error
    },

    clearError() {
      this.error = null
    },

    async fetchStatistics() {
      try {
        this.setLoading(true)
        this.clearError()
        
        const data = await jurimetriaAPI.getStatistics()
        this.statistics = data
        
        return data
      } catch (error) {
        this.setError('Erro ao carregar estatísticas: ' + error.message)
        throw error
      } finally {
        this.setLoading(false)
      }
    },

    async fetchOptions() {
      try {
        this.setLoading(true)
        this.clearError()
        
        const data = await jurimetriaAPI.getOptions()
        this.options = data
        
        return data
      } catch (error) {
        this.setError('Erro ao carregar opções: ' + error.message)
        throw error
      } finally {
        this.setLoading(false)
      }
    },

    async fetchTrends() {
      try {
        this.setLoading(true)
        this.clearError()
        
        const data = await jurimetriaAPI.getTrends()
        this.trends = data
        
        return data
      } catch (error) {
        this.setError('Erro ao carregar tendências: ' + error.message)
        throw error
      } finally {
        this.setLoading(false)
      }
    },

    async makePrediction(casoData) {
      try {
        this.setLoading(true)
        this.clearError()
        
        const prediction = await jurimetriaAPI.predict(casoData)
        
        // Salvar predição
        this.lastPrediction = {
          ...prediction,
          caso: casoData,
          timestamp: new Date().toISOString()
        }
        
        // Adicionar ao histórico
        this.predictionHistory.unshift(this.lastPrediction)
        
        // Manter apenas os últimos 50 registros
        if (this.predictionHistory.length > 50) {
          this.predictionHistory = this.predictionHistory.slice(0, 50)
        }
        
        return prediction
      } catch (error) {
        this.setError('Erro ao fazer predição: ' + error.message)
        throw error
      } finally {
        this.setLoading(false)
      }
    },

    async makeBatchPrediction(casos) {
      try {
        this.setLoading(true)
        this.clearError()
        
        const result = await jurimetriaAPI.batchPredict(casos)
        
        return result
      } catch (error) {
        this.setError('Erro ao fazer predição em lote: ' + error.message)
        throw error
      } finally {
        this.setLoading(false)
      }
    },

    async getRiskAssessment(params) {
      try {
        this.setLoading(true)
        this.clearError()
        
        const result = await jurimetriaAPI.getRiskAssessment(params)
        
        return result
      } catch (error) {
        this.setError('Erro ao avaliar risco: ' + error.message)
        throw error
      } finally {
        this.setLoading(false)
      }
    },

    clearPredictionHistory() {
      this.predictionHistory = []
      this.lastPrediction = null
    }
  }
})

