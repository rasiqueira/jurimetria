<template>
  <q-page class="q-pa-md">
    <!-- Header -->
    <div class="row q-mb-lg">
      <div class="col">
        <h4 class="text-primary q-my-none">
          <q-icon name="trending_up" class="q-mr-sm" />
          Analytics e Tendências
        </h4>
        <p class="text-grey-7 q-mb-none">
          Insights avançados e análises de tendências do TRT 18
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
    <div v-if="store.isLoading && !trends" class="text-center q-py-xl">
      <q-spinner-dots size="50px" color="primary" />
      <div class="text-grey-7 q-mt-md">Carregando analytics...</div>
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
    <div v-else-if="trends">
      <!-- Insights Cards -->
      <div class="row q-gutter-md q-mb-lg">
        <div class="col-12">
          <q-card class="bg-gradient-primary text-white">
            <q-card-section>
              <div class="text-h6 q-mb-md">
                <q-icon name="lightbulb" class="q-mr-sm" />
                Insights Principais
              </div>
              <div class="row q-gutter-md">
                <div v-for="(insight, index) in trends.insights" :key="index" class="col-12 col-md-6">
                  <div class="bg-white bg-opacity-20 rounded-borders q-pa-md">
                    <q-icon name="check_circle" class="q-mr-sm" />
                    {{ insight }}
                  </div>
                </div>
              </div>
            </q-card-section>
          </q-card>
        </div>
      </div>

      <!-- Analysis Cards -->
      <div class="row q-gutter-md q-mb-lg">
        <!-- Análise por Complexidade -->
        <div class="col-12 col-md-6">
          <q-card>
            <q-card-section>
              <div class="text-h6 text-primary q-mb-md">
                <q-icon name="settings" class="q-mr-sm" />
                Análise por Complexidade
              </div>
              
              <div v-for="(data, complexidade) in trends.complexidade_analysis" :key="complexidade">
                <div class="text-subtitle1 text-weight-bold q-mb-sm">{{ complexidade }}</div>
                
                <div class="row q-gutter-sm q-mb-md">
                  <div class="col">
                    <q-card class="bg-blue-1">
                      <q-card-section class="text-center q-pa-sm">
                        <div class="text-body2 text-weight-bold">{{ data.tempo_tramitacao_dias.toFixed(0) }} dias</div>
                        <div class="text-caption">Tempo Médio</div>
                      </q-card-section>
                    </q-card>
                  </div>
                  <div class="col">
                    <q-card class="bg-green-1">
                      <q-card-section class="text-center q-pa-sm">
                        <div class="text-body2 text-weight-bold">{{ formatCurrency(data.valor_concedido) }}</div>
                        <div class="text-caption">Valor Médio</div>
                      </q-card-section>
                    </q-card>
                  </div>
                  <div class="col">
                    <q-card class="bg-orange-1">
                      <q-card-section class="text-center q-pa-sm">
                        <div class="text-body2 text-weight-bold">{{ data.resultado.toFixed(1) }}%</div>
                        <div class="text-caption">Taxa Sucesso</div>
                      </q-card-section>
                    </q-card>
                  </div>
                </div>
              </div>
            </q-card-section>
          </q-card>
        </div>

        <!-- Análise por Porte da Empresa -->
        <div class="col-12 col-md-6">
          <q-card>
            <q-card-section>
              <div class="text-h6 text-primary q-mb-md">
                <q-icon name="business" class="q-mr-sm" />
                Análise por Porte da Empresa
              </div>
              
              <div v-for="(data, porte) in trends.porte_empresa_analysis" :key="porte">
                <div class="text-subtitle1 text-weight-bold q-mb-sm">{{ porte }}</div>
                
                <div class="row q-gutter-sm q-mb-md">
                  <div class="col">
                    <q-card class="bg-purple-1">
                      <q-card-section class="text-center q-pa-sm">
                        <div class="text-body2 text-weight-bold">{{ formatCurrency(data.valor_concedido) }}</div>
                        <div class="text-caption">Valor Médio</div>
                      </q-card-section>
                    </q-card>
                  </div>
                  <div class="col">
                    <q-card class="bg-teal-1">
                      <q-card-section class="text-center q-pa-sm">
                        <div class="text-body2 text-weight-bold">{{ data.liberacao_provisoria.toFixed(1) }}%</div>
                        <div class="text-caption">Liberação Provisória</div>
                      </q-card-section>
                    </q-card>
                  </div>
                  <div class="col">
                    <q-card class="bg-pink-1">
                      <q-card-section class="text-center q-pa-sm">
                        <div class="text-body2 text-weight-bold">{{ data.resultado.toFixed(1) }}%</div>
                        <div class="text-caption">Taxa Sucesso</div>
                      </q-card-section>
                    </q-card>
                  </div>
                </div>
              </div>
            </q-card-section>
          </q-card>
        </div>
      </div>

      <!-- Top Tipos de Ação -->
      <div class="row q-gutter-md q-mb-lg">
        <div class="col-12">
          <q-card>
            <q-card-section>
              <div class="text-h6 text-primary q-mb-md">
                <q-icon name="star" class="q-mr-sm" />
                Top 5 - Tipos de Ação Mais Bem-Sucedidos
              </div>
              
              <div class="chart-container">
                <canvas ref="topTiposChart"></canvas>
              </div>
            </q-card-section>
          </q-card>
        </div>
      </div>

      <!-- Comparativo de Métricas -->
      <div class="row q-gutter-md q-mb-lg">
        <div class="col-12">
          <q-card>
            <q-card-section>
              <div class="text-h6 text-primary q-mb-md">
                <q-icon name="compare_arrows" class="q-mr-sm" />
                Comparativo de Métricas por Complexidade
              </div>
              
              <div class="chart-container">
                <canvas ref="comparativoChart"></canvas>
              </div>
            </q-card-section>
          </q-card>
        </div>
      </div>

      <!-- Recomendações Estratégicas -->
      <div class="row q-gutter-md">
        <div class="col-12 col-md-6">
          <q-card class="bg-green-1">
            <q-card-section>
              <div class="text-h6 text-positive q-mb-md">
                <q-icon name="thumb_up" class="q-mr-sm" />
                Oportunidades
              </div>
              <q-list>
                <q-item>
                  <q-item-section avatar>
                    <q-icon name="trending_up" color="positive" />
                  </q-item-section>
                  <q-item-section>
                    <q-item-label>Focar em ações de horas extras</q-item-label>
                    <q-item-label caption>Alta taxa de sucesso (85%+)</q-item-label>
                  </q-item-section>
                </q-item>
                <q-item>
                  <q-item-section avatar>
                    <q-icon name="speed" color="positive" />
                  </q-item-section>
                  <q-item-section>
                    <q-item-label>Priorizar casos de baixa complexidade</q-item-label>
                    <q-item-label caption>Tramitação 40% mais rápida</q-item-label>
                  </q-item-section>
                </q-item>
                <q-item>
                  <q-item-section avatar>
                    <q-icon name="business" color="positive" />
                  </q-item-section>
                  <q-item-section>
                    <q-item-label>Estratégia diferenciada para grandes empresas</q-item-label>
                    <q-item-label caption>Maior chance de liberação provisória</q-item-label>
                  </q-item-section>
                </q-item>
              </q-list>
            </q-card-section>
          </q-card>
        </div>

        <div class="col-12 col-md-6">
          <q-card class="bg-orange-1">
            <q-card-section>
              <div class="text-h6 text-warning q-mb-md">
                <q-icon name="warning" class="q-mr-sm" />
                Pontos de Atenção
              </div>
              <q-list>
                <q-item>
                  <q-item-section avatar>
                    <q-icon name="schedule" color="warning" />
                  </q-item-section>
                  <q-item-section>
                    <q-item-label>Casos complexos demandam mais tempo</q-item-label>
                    <q-item-label caption>Planejamento de recursos necessário</q-item-label>
                  </q-item-section>
                </q-item>
                <q-item>
                  <q-item-section avatar>
                    <q-icon name="gavel" color="warning" />
                  </q-item-section>
                  <q-item-section>
                    <q-item-label>Variação entre magistrados</q-item-label>
                    <q-item-label caption>Considerar histórico específico</q-item-label>
                  </q-item-section>
                </q-item>
                <q-item>
                  <q-item-section avatar>
                    <q-icon name="account_balance" color="warning" />
                  </q-item-section>
                  <q-item-section>
                    <q-item-label>Diferenças entre varas</q-item-label>
                    <q-item-label caption>Análise por vara recomendada</q-item-label>
                  </q-item-section>
                </q-item>
              </q-list>
            </q-card-section>
          </q-card>
        </div>
      </div>

      <!-- ROI e Benefícios -->
      <div class="row q-gutter-md q-mt-lg">
        <div class="col-12">
          <q-card class="bg-blue-1">
            <q-card-section>
              <div class="text-h6 text-primary q-mb-md">
                <q-icon name="monetization_on" class="q-mr-sm" />
                ROI Estimado do Sistema
              </div>
              
              <div class="row q-gutter-md">
                <div class="col-12 col-md-3">
                  <div class="text-center">
                    <div class="text-h4 text-weight-bold text-positive">25-40%</div>
                    <div class="text-body2">Redução de Custos Processuais</div>
                  </div>
                </div>
                <div class="col-12 col-md-3">
                  <div class="text-center">
                    <div class="text-h4 text-weight-bold text-info">15-30%</div>
                    <div class="text-body2">Melhoria na Taxa de Sucesso</div>
                  </div>
                </div>
                <div class="col-12 col-md-3">
                  <div class="text-center">
                    <div class="text-h4 text-weight-bold text-warning">20-35%</div>
                    <div class="text-body2">Otimização de Tempo</div>
                  </div>
                </div>
                <div class="col-12 col-md-3">
                  <div class="text-center">
                    <div class="text-h4 text-weight-bold text-primary">6-12 meses</div>
                    <div class="text-body2">Payback Estimado</div>
                  </div>
                </div>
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
  name: 'Analytics',
  setup() {
    const store = useJurimetriaStore()
    const topTiposChart = ref(null)
    const comparativoChart = ref(null)
    
    const trends = computed(() => store.getTrends)

    const formatCurrency = (value) => {
      return new Intl.NumberFormat('pt-BR', {
        style: 'currency',
        currency: 'BRL',
        maximumFractionDigits: 0
      }).format(value)
    }

    const createTopTiposChart = () => {
      if (!topTiposChart.value || !trends.value) return

      const ctx = topTiposChart.value.getContext('2d')
      const data = trends.value.top_tipos_acao
      
      new Chart(ctx, {
        type: 'bar',
        data: {
          labels: Object.keys(data),
          datasets: [{
            label: 'Taxa de Sucesso (%)',
            data: Object.values(data),
            backgroundColor: [
              '#4CAF50',
              '#2196F3',
              '#FF9800',
              '#9C27B0',
              '#F44336'
            ],
            borderColor: [
              '#388E3C',
              '#1976D2',
              '#F57C00',
              '#7B1FA2',
              '#D32F2F'
            ],
            borderWidth: 2
          }]
        },
        options: {
          responsive: true,
          maintainAspectRatio: false,
          scales: {
            y: {
              beginAtZero: true,
              max: 100,
              ticks: {
                callback: function(value) {
                  return value + '%'
                }
              }
            }
          },
          plugins: {
            legend: {
              display: false
            },
            tooltip: {
              callbacks: {
                label: function(context) {
                  return context.parsed.y.toFixed(1) + '%'
                }
              }
            }
          }
        }
      })
    }

    const createComparativoChart = () => {
      if (!comparativoChart.value || !trends.value) return

      const ctx = comparativoChart.value.getContext('2d')
      const complexidades = Object.keys(trends.value.complexidade_analysis)
      
      new Chart(ctx, {
        type: 'radar',
        data: {
          labels: ['Taxa de Sucesso (%)', 'Tempo Relativo', 'Valor Relativo'],
          datasets: complexidades.map((complexidade, index) => {
            const data = trends.value.complexidade_analysis[complexidade]
            const colors = ['#4CAF50', '#FF9800', '#F44336']
            
            // Normalizar dados para escala 0-100
            const tempoNormalizado = 100 - (data.tempo_tramitacao_dias / 400 * 100) // Inverso para que menor tempo = maior valor
            const valorNormalizado = data.valor_concedido / 50000 * 100 // Normalizar para escala 0-100
            
            return {
              label: complexidade,
              data: [data.resultado, tempoNormalizado, valorNormalizado],
              backgroundColor: colors[index] + '20',
              borderColor: colors[index],
              borderWidth: 2,
              pointBackgroundColor: colors[index],
              pointBorderColor: '#fff',
              pointHoverBackgroundColor: '#fff',
              pointHoverBorderColor: colors[index]
            }
          })
        },
        options: {
          responsive: true,
          maintainAspectRatio: false,
          scales: {
            r: {
              beginAtZero: true,
              max: 100,
              ticks: {
                stepSize: 20
              }
            }
          },
          plugins: {
            legend: {
              position: 'bottom'
            }
          }
        }
      })
    }

    const refreshData = async () => {
      try {
        await store.fetchTrends()
        await nextTick()
        createTopTiposChart()
        createComparativoChart()
      } catch (error) {
        console.error('Erro ao carregar analytics:', error)
      }
    }

    onMounted(async () => {
      await refreshData()
    })

    return {
      store,
      trends,
      topTiposChart,
      comparativoChart,
      formatCurrency,
      refreshData
    }
  }
}
</script>

<style scoped>
.chart-container {
  height: 400px;
  position: relative;
}

.bg-gradient-primary {
  background: linear-gradient(135deg, #1976D2 0%, #42A5F5 100%);
}

.bg-opacity-20 {
  background-color: rgba(255, 255, 255, 0.2) !important;
}
</style>

