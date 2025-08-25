<template>
  <q-page class="q-pa-md">
    <!-- Header -->
    <div class="row q-mb-lg">
      <div class="col">
        <h4 class="text-primary q-my-none">
          <q-icon name="dashboard" class="q-mr-sm" />
          Dashboard - Visão Geral
        </h4>
        <p class="text-grey-7 q-mb-none">
          Estatísticas e insights baseados em dados históricos do TRT 18
        </p>
      </div>
      <div class="col-auto">
        <q-btn
          color="primary"
          icon="refresh"
          label="Atualizar"
          @click="refreshData"
          :loading="store.isLoading"
        />
      </div>
    </div>

    <!-- Loading -->
    <div v-if="store.isLoading && !statistics" class="text-center q-py-xl">
      <q-spinner-dots size="50px" color="primary" />
      <div class="text-grey-7 q-mt-md">Carregando dados...</div>
    </div>

    <!-- Error -->
    <q-banner v-else-if="store.hasError" class="bg-negative text-white q-mb-md">
      <template v-slot:avatar>
        <q-icon name="error" />
      </template>
      {{ store.error }}
      <template v-slot:action>
        <q-btn flat label="Tentar novamente" @click="refreshData" />
      </template>
    </q-banner>

    <!-- Content -->
    <div v-else-if="statistics">
      <!-- KPI Cards -->
      <div class="row q-gutter-md q-mb-lg">
        <div class="col-12 col-md-3">
          <q-card class="bg-primary text-white">
            <q-card-section>
              <div class="text-h6">
                <q-icon name="folder" class="q-mr-sm" />
                Total de Processos
              </div>
              <div class="text-h4 text-weight-bold">
                {{ formatNumber(statistics.total_processos) }}
              </div>
              <div class="text-caption">Base histórica analisada</div>
            </q-card-section>
          </q-card>
        </div>

        <div class="col-12 col-md-3">
          <q-card class="bg-positive text-white">
            <q-card-section>
              <div class="text-h6">
                <q-icon name="trending_up" class="q-mr-sm" />
                Taxa de Procedência
              </div>
              <div class="text-h4 text-weight-bold">
                {{ statistics.taxa_procedencia }}%
              </div>
              <div class="text-caption">Casos procedentes + parciais</div>
            </q-card-section>
          </q-card>
        </div>

        <div class="col-12 col-md-3">
          <q-card class="bg-info text-white">
            <q-card-section>
              <div class="text-h6">
                <q-icon name="attach_money" class="q-mr-sm" />
                Valor Médio
              </div>
              <div class="text-h4 text-weight-bold">
                {{ formatCurrency(statistics.valor_medio_concedido) }}
              </div>
              <div class="text-caption">Valor médio concedido</div>
            </q-card-section>
          </q-card>
        </div>

        <div class="col-12 col-md-3">
          <q-card class="bg-warning text-white">
            <q-card-section>
              <div class="text-h6">
                <q-icon name="schedule" class="q-mr-sm" />
                Tempo Médio
              </div>
              <div class="text-h4 text-weight-bold">
                {{ Math.round(statistics.tempo_medio_dias) }} dias
              </div>
              <div class="text-caption">Tempo de tramitação</div>
            </q-card-section>
          </q-card>
        </div>
      </div>

      <!-- Charts Row -->
      <div class="row q-gutter-md q-mb-lg">
        <!-- Distribuição de Resultados -->
        <div class="col-12 col-md-6">
          <q-card>
            <q-card-section>
              <div class="text-h6 text-primary">
                <q-icon name="pie_chart" class="q-mr-sm" />
                Distribuição de Resultados
              </div>
            </q-card-section>
            <q-card-section>
              <div class="chart-container">
                <canvas ref="resultadosChart"></canvas>
              </div>
            </q-card-section>
          </q-card>
        </div>

        <!-- Taxa de Sucesso por Tipo -->
        <div class="col-12 col-md-6">
          <q-card>
            <q-card-section>
              <div class="text-h6 text-primary">
                <q-icon name="bar_chart" class="q-mr-sm" />
                Top 5 - Taxa de Sucesso por Tipo
              </div>
            </q-card-section>
            <q-card-section>
              <div class="chart-container">
                <canvas ref="sucessoChart"></canvas>
              </div>
            </q-card-section>
          </q-card>
        </div>
      </div>

      <!-- Insights e Métricas -->
      <div class="row q-gutter-md">
        <!-- Insights -->
        <div class="col-12 col-md-6">
          <q-card>
            <q-card-section>
              <div class="text-h6 text-primary">
                <q-icon name="lightbulb" class="q-mr-sm" />
                Insights Principais
              </div>
            </q-card-section>
            <q-card-section>
              <q-list>
                <q-item>
                  <q-item-section avatar>
                    <q-icon name="check_circle" color="positive" />
                  </q-item-section>
                  <q-item-section>
                    <q-item-label>Taxa de liberação provisória: {{ statistics.taxa_liberacao_provisoria }}%</q-item-label>
                    <q-item-label caption>Casos com liberação antecipada de valores</q-item-label>
                  </q-item-section>
                </q-item>

                <q-item>
                  <q-item-section avatar>
                    <q-icon name="trending_up" color="info" />
                  </q-item-section>
                  <q-item-section>
                    <q-item-label>Ações de horas extras têm alta taxa de sucesso</q-item-label>
                    <q-item-label caption>Recomendação: priorizar esses casos</q-item-label>
                  </q-item-section>
                </q-item>

                <q-item>
                  <q-item-section avatar>
                    <q-icon name="business" color="warning" />
                  </q-item-section>
                  <q-item-section>
                    <q-item-label>Empresas grandes têm maior chance de liberação</q-item-label>
                    <q-item-label caption>Estratégia diferenciada por porte</q-item-label>
                  </q-item-section>
                </q-item>

                <q-item>
                  <q-item-section avatar>
                    <q-icon name="speed" color="primary" />
                  </q-item-section>
                  <q-item-section>
                    <q-item-label>Casos simples tramitam 40% mais rápido</q-item-label>
                    <q-item-label caption>Importância da triagem inicial</q-item-label>
                  </q-item-section>
                </q-item>
              </q-list>
            </q-card-section>
          </q-card>
        </div>

        <!-- Valor por Setor -->
        <div class="col-12 col-md-6">
          <q-card>
            <q-card-section>
              <div class="text-h6 text-primary">
                <q-icon name="business_center" class="q-mr-sm" />
                Valor Médio por Setor
              </div>
            </q-card-section>
            <q-card-section>
              <q-list>
                <q-item
                  v-for="(valor, setor) in topSetores"
                  :key="setor"
                >
                  <q-item-section>
                    <q-item-label>{{ setor }}</q-item-label>
                    <q-item-label caption>{{ formatCurrency(valor) }}</q-item-label>
                  </q-item-section>
                  <q-item-section side>
                    <q-linear-progress
                      :value="valor / maxValorSetor"
                      color="primary"
                      size="8px"
                      class="q-mt-sm"
                      style="width: 100px"
                    />
                  </q-item-section>
                </q-item>
              </q-list>
            </q-card-section>
          </q-card>
        </div>
      </div>

      <!-- Quick Actions -->
      <div class="row q-gutter-md q-mt-lg">
        <div class="col-12">
          <q-card class="bg-grey-1">
            <q-card-section>
              <div class="text-h6 text-primary q-mb-md">
                <q-icon name="flash_on" class="q-mr-sm" />
                Ações Rápidas
              </div>
              <div class="row q-gutter-md">
                <q-btn
                  color="primary"
                  icon="psychology"
                  label="Nova Predição"
                  @click="$router.push('/predicao')"
                  size="lg"
                />
                <q-btn
                  color="secondary"
                  icon="batch_prediction"
                  label="Análise em Lote"
                  @click="$router.push('/batch')"
                  size="lg"
                />
                <q-btn
                  color="info"
                  icon="analytics"
                  label="Ver Analytics"
                  @click="$router.push('/analytics')"
                  size="lg"
                />
                <q-btn
                  color="accent"
                  icon="api"
                  label="Documentação API"
                  @click="openAPI"
                  size="lg"
                />
              </div>
            </q-card-section>
          </q-card>
        </div>
      </div>
    </div>
  </q-page>
</template>

<script>
import { ref, onMounted, computed, nextTick } from 'vue'
import { useJurimetriaStore } from '../stores/jurimetria'
import { Chart, registerables } from 'chart.js'

Chart.register(...registerables)

export default {
  name: 'Dashboard',
  setup() {
    const store = useJurimetriaStore()
    const resultadosChart = ref(null)
    const sucessoChart = ref(null)
    
    const statistics = computed(() => store.getStatistics)
    
    const topSetores = computed(() => {
      if (!statistics.value?.valor_por_setor) return {}
      
      const setores = Object.entries(statistics.value.valor_por_setor)
        .sort(([,a], [,b]) => b - a)
        .slice(0, 5)
      
      return Object.fromEntries(setores)
    })
    
    const maxValorSetor = computed(() => {
      if (!statistics.value?.valor_por_setor) return 1
      return Math.max(...Object.values(statistics.value.valor_por_setor))
    })

    const formatNumber = (num) => {
      return new Intl.NumberFormat('pt-BR').format(num)
    }

    const formatCurrency = (value) => {
      return new Intl.NumberFormat('pt-BR', {
        style: 'currency',
        currency: 'BRL'
      }).format(value)
    }

    const createResultadosChart = () => {
      if (!resultadosChart.value || !statistics.value) return

      const ctx = resultadosChart.value.getContext('2d')
      const data = statistics.value.distribuicao_resultados

      new Chart(ctx, {
        type: 'doughnut',
        data: {
          labels: Object.keys(data),
          datasets: [{
            data: Object.values(data),
            backgroundColor: [
              '#4CAF50',
              '#F44336',
              '#FF9800'
            ],
            borderWidth: 2,
            borderColor: '#fff'
          }]
        },
        options: {
          responsive: true,
          maintainAspectRatio: false,
          plugins: {
            legend: {
              position: 'bottom'
            }
          }
        }
      })
    }

    const createSucessoChart = () => {
      if (!sucessoChart.value || !statistics.value) return

      const ctx = sucessoChart.value.getContext('2d')
      const data = statistics.value.sucesso_por_tipo
      
      // Top 5 tipos com maior taxa de sucesso
      const sortedData = Object.entries(data)
        .sort(([,a], [,b]) => b - a)
        .slice(0, 5)

      new Chart(ctx, {
        type: 'bar',
        data: {
          labels: sortedData.map(([tipo]) => tipo),
          datasets: [{
            label: 'Taxa de Sucesso (%)',
            data: sortedData.map(([,taxa]) => taxa),
            backgroundColor: '#2196F3',
            borderColor: '#1976D2',
            borderWidth: 1
          }]
        },
        options: {
          responsive: true,
          maintainAspectRatio: false,
          scales: {
            y: {
              beginAtZero: true,
              max: 100
            }
          },
          plugins: {
            legend: {
              display: false
            }
          }
        }
      })
    }

    const refreshData = async () => {
      try {
        await store.fetchStatistics()
        await nextTick()
        createResultadosChart()
        createSucessoChart()
      } catch (error) {
        console.error('Erro ao carregar dados:', error)
      }
    }

    const openAPI = () => {
      window.open('http://localhost:8000/docs', '_blank')
    }

    onMounted(async () => {
      await refreshData()
    })

    return {
      store,
      statistics,
      topSetores,
      maxValorSetor,
      resultadosChart,
      sucessoChart,
      formatNumber,
      formatCurrency,
      refreshData,
      openAPI
    }
  }
}
</script>

<style scoped>
.chart-container {
  height: 300px;
  position: relative;
}
</style>

