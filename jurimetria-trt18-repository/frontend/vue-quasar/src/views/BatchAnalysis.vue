<template>
  <q-page class="q-pa-md">
    <!-- Header -->
    <div class="row q-mb-lg">
      <div class="col">
        <h4 class="text-primary q-my-none">
          <q-icon name="batch_prediction" class="q-mr-sm" />
          Análise em Lote
        </h4>
        <p class="text-grey-7 q-mb-none">
          Análise preditiva para múltiplos casos trabalhistas
        </p>
      </div>
    </div>

    <div class="row q-gutter-lg">
      <!-- Input de Casos -->
      <div class="col-12 col-md-6">
        <q-card>
          <q-card-section>
            <div class="text-h6 text-primary q-mb-md">
              <q-icon name="upload" class="q-mr-sm" />
              Entrada de Dados
            </div>

            <q-tabs v-model="inputMethod" class="text-primary q-mb-md">
              <q-tab name="manual" label="Manual" icon="edit" />
              <q-tab name="csv" label="Upload CSV" icon="upload_file" />
            </q-tabs>

            <q-tab-panels v-model="inputMethod">
              <!-- Entrada Manual -->
              <q-tab-panel name="manual">
                <div class="q-mb-md">
                  <q-btn
                    color="primary"
                    icon="add"
                    label="Adicionar Caso"
                    @click="addCase"
                    :disable="!options"
                  />
                  <q-btn
                    color="secondary"
                    icon="auto_fix_high"
                    label="Gerar Exemplos"
                    @click="generateExamples"
                    class="q-ml-sm"
                    :disable="!options"
                  />
                </div>

                <!-- Lista de Casos -->
                <div v-if="cases.length > 0">
                  <div class="text-subtitle2 q-mb-sm">
                    Casos Adicionados ({{ cases.length }})
                  </div>
                  
                  <q-list bordered separator>
                    <q-item v-for="(caso, index) in cases" :key="index">
                      <q-item-section>
                        <q-item-label>{{ caso.tipo_acao }} - {{ caso.setor_empresa }}</q-item-label>
                        <q-item-label caption>
                          {{ formatCurrency(caso.valor_causa) }} | {{ caso.porte_empresa }}
                        </q-item-label>
                      </q-item-section>
                      <q-item-section side>
                        <q-btn
                          flat
                          round
                          icon="edit"
                          @click="editCase(index)"
                          size="sm"
                        />
                        <q-btn
                          flat
                          round
                          icon="delete"
                          @click="removeCase(index)"
                          size="sm"
                          color="negative"
                        />
                      </q-item-section>
                    </q-item>
                  </q-list>
                </div>

                <div v-else class="text-center q-py-lg text-grey-6">
                  <q-icon name="inbox" size="48px" />
                  <div class="q-mt-sm">Nenhum caso adicionado</div>
                </div>
              </q-tab-panel>

              <!-- Upload CSV -->
              <q-tab-panel name="csv">
                <q-file
                  v-model="csvFile"
                  label="Selecionar arquivo CSV"
                  accept=".csv"
                  outlined
                  @update:model-value="processCsvFile"
                >
                  <template v-slot:prepend>
                    <q-icon name="attach_file" />
                  </template>
                </q-file>

                <div class="q-mt-md">
                  <q-btn
                    color="info"
                    icon="download"
                    label="Baixar Template CSV"
                    @click="downloadTemplate"
                    flat
                  />
                </div>

                <q-banner v-if="csvError" class="bg-negative text-white q-mt-md">
                  <template v-slot:avatar>
                    <q-icon name="error" />
                  </template>
                  {{ csvError }}
                </q-banner>
              </q-tab-panel>
            </q-tab-panels>

            <!-- Botão de Análise -->
            <div class="q-mt-lg">
              <q-btn
                color="primary"
                icon="batch_prediction"
                label="Analisar Lote"
                @click="analyzeBatch"
                :loading="store.isLoading"
                :disable="cases.length === 0"
                size="lg"
              />
              <q-btn
                color="grey"
                icon="clear"
                label="Limpar Todos"
                @click="clearAll"
                outline
                class="q-ml-sm"
              />
            </div>
          </q-card-section>
        </q-card>
      </div>

      <!-- Resultados -->
      <div class="col-12 col-md-6">
        <!-- Resumo dos Resultados -->
        <q-card v-if="batchResults" class="q-mb-md">
          <q-card-section>
            <div class="text-h6 text-primary q-mb-md">
              <q-icon name="summarize" class="q-mr-sm" />
              Resumo da Análise
            </div>

            <!-- KPIs do Lote -->
            <div class="row q-gutter-md q-mb-md">
              <div class="col">
                <q-card class="bg-primary text-white">
                  <q-card-section class="text-center">
                    <div class="text-h6">{{ batchResults.total_casos }}</div>
                    <div class="text-caption">Total de Casos</div>
                  </q-card-section>
                </q-card>
              </div>
              <div class="col">
                <q-card class="bg-positive text-white">
                  <q-card-section class="text-center">
                    <div class="text-h6">{{ batchResults.resumo.taxa_sucesso_estimada.toFixed(1) }}%</div>
                    <div class="text-caption">Taxa de Sucesso</div>
                  </q-card-section>
                </q-card>
              </div>
            </div>

            <div class="row q-gutter-md">
              <div class="col">
                <q-card class="bg-info text-white">
                  <q-card-section class="text-center">
                    <div class="text-h6">{{ formatCurrency(batchResults.resumo.valor_total_estimado) }}</div>
                    <div class="text-caption">Valor Total Estimado</div>
                  </q-card-section>
                </q-card>
              </div>
              <div class="col">
                <q-card class="bg-warning text-white">
                  <q-card-section class="text-center">
                    <div class="text-h6">{{ Math.round(batchResults.resumo.tempo_medio_estimado) }} dias</div>
                    <div class="text-caption">Tempo Médio</div>
                  </q-card-section>
                </q-card>
              </div>
            </div>

            <!-- Distribuição de Resultados -->
            <div class="q-mt-md">
              <div class="text-subtitle2 q-mb-sm">Distribuição de Resultados Previstos:</div>
              <div v-for="(count, resultado) in batchResults.resumo.distribuicao_resultados" :key="resultado" class="q-mb-sm">
                <div class="row items-center">
                  <div class="col-4 text-body2">{{ resultado }}</div>
                  <div class="col-6">
                    <q-linear-progress
                      :value="count / batchResults.total_casos"
                      :color="getResultColor(resultado, true)"
                      size="12px"
                      rounded
                    />
                  </div>
                  <div class="col-2 text-right text-body2">{{ count }}</div>
                </div>
              </div>
            </div>
          </q-card-section>
        </q-card>

        <!-- Resultados Detalhados -->
        <q-card v-if="batchResults">
          <q-card-section>
            <div class="text-h6 text-primary q-mb-md">
              <q-icon name="list" class="q-mr-sm" />
              Resultados Detalhados
            </div>

            <q-table
              :rows="batchResults.predicoes.filter(p => p.success)"
              :columns="tableColumns"
              row-key="caso_id"
              :pagination="{ rowsPerPage: 10 }"
              dense
            >
              <template v-slot:body-cell-resultado_previsto="props">
                <q-td :props="props">
                  <q-chip
                    :color="getResultColor(props.value, true)"
                    text-color="white"
                    size="sm"
                  >
                    {{ props.value }}
                  </q-chip>
                </q-td>
              </template>

              <template v-slot:body-cell-valor_estimado="props">
                <q-td :props="props">
                  {{ formatCurrency(props.value) }}
                </q-td>
              </template>

              <template v-slot:body-cell-tempo_estimado_dias="props">
                <q-td :props="props">
                  {{ props.value }} dias
                </q-td>
              </template>

              <template v-slot:body-cell-confianca_predicao="props">
                <q-td :props="props">
                  <q-linear-progress
                    :value="props.value / 100"
                    color="primary"
                    size="8px"
                    rounded
                  />
                  <div class="text-caption text-center">{{ props.value.toFixed(1) }}%</div>
                </q-td>
              </template>
            </q-table>

            <!-- Botões de Ação -->
            <div class="q-mt-md">
              <q-btn
                color="primary"
                icon="download"
                label="Exportar Resultados"
                @click="exportResults"
              />
              <q-btn
                color="secondary"
                icon="share"
                label="Compartilhar"
                @click="shareResults"
                class="q-ml-sm"
              />
            </div>
          </q-card-section>
        </q-card>

        <!-- Instruções -->
        <q-card v-else class="bg-blue-1">
          <q-card-section>
            <div class="text-h6 text-primary q-mb-md">
              <q-icon name="info" class="q-mr-sm" />
              Como Usar a Análise em Lote
            </div>
            <q-list>
              <q-item>
                <q-item-section avatar>
                  <q-icon name="looks_one" color="primary" />
                </q-item-section>
                <q-item-section>
                  <q-item-label>Adicione casos manualmente ou faça upload de um CSV</q-item-label>
                </q-item-section>
              </q-item>
              <q-item>
                <q-item-section avatar>
                  <q-icon name="looks_two" color="primary" />
                </q-item-section>
                <q-item-section>
                  <q-item-label>Clique em "Analisar Lote" para processar todos os casos</q-item-label>
                </q-item-section>
              </q-item>
              <q-item>
                <q-item-section avatar>
                  <q-icon name="looks_3" color="primary" />
                </q-item-section>
                <q-item-section>
                  <q-item-label>Visualize o resumo e resultados detalhados</q-item-label>
                </q-item-section>
              </q-item>
              <q-item>
                <q-item-section avatar>
                  <q-icon name="looks_4" color="primary" />
                </q-item-section>
                <q-item-section>
                  <q-item-label>Exporte os resultados para análise posterior</q-item-label>
                </q-item-section>
              </q-item>
            </q-list>
          </q-card-section>
        </q-card>
      </div>
    </div>

    <!-- Dialog para Adicionar/Editar Caso -->
    <q-dialog v-model="showCaseDialog" persistent>
      <q-card style="min-width: 500px">
        <q-card-section>
          <div class="text-h6">{{ editingIndex >= 0 ? 'Editar' : 'Adicionar' }} Caso</div>
        </q-card-section>

        <q-card-section>
          <q-form @submit="saveCaseDialog" class="q-gutter-md">
            <q-select
              v-model="dialogForm.tipo_acao"
              :options="options?.tipos_acao || []"
              label="Tipo de Ação"
              outlined
              :rules="[val => !!val || 'Campo obrigatório']"
            />
            <q-select
              v-model="dialogForm.setor_empresa"
              :options="options?.setores_empresa || []"
              label="Setor da Empresa"
              outlined
              :rules="[val => !!val || 'Campo obrigatório']"
            />
            <q-select
              v-model="dialogForm.porte_empresa"
              :options="options?.portes_empresa || []"
              label="Porte da Empresa"
              outlined
              :rules="[val => !!val || 'Campo obrigatório']"
            />
            <q-input
              v-model.number="dialogForm.valor_causa"
              type="number"
              label="Valor da Causa (R$)"
              outlined
              :rules="[val => !!val || 'Campo obrigatório']"
            />
          </q-form>
        </q-card-section>

        <q-card-actions align="right">
          <q-btn flat label="Cancelar" @click="showCaseDialog = false" />
          <q-btn color="primary" label="Salvar" @click="saveCaseDialog" />
        </q-card-actions>
      </q-card>
    </q-dialog>
  </q-page>
</template>

<script>
import { ref, reactive, onMounted } from 'vue'
import { useJurimetriaStore } from '../stores/jurimetria'
import { useQuasar } from 'quasar'

export default {
  name: 'BatchAnalysis',
  setup() {
    const $q = useQuasar()
    const store = useJurimetriaStore()
    
    const inputMethod = ref('manual')
    const cases = ref([])
    const batchResults = ref(null)
    const options = ref(null)
    const csvFile = ref(null)
    const csvError = ref('')
    const showCaseDialog = ref(false)
    const editingIndex = ref(-1)
    
    const dialogForm = reactive({
      tipo_acao: '',
      setor_empresa: '',
      porte_empresa: '',
      vara: 'Vara 1ª',
      magistrado: 'Juiz 1',
      tempo_servico_meses: 24,
      salario_base: 3000,
      valor_causa: null,
      complexidade: 'Média',
      tem_advogado: true,
      historico_empresa: 'Regular'
    })

    const tableColumns = [
      { name: 'caso_id', label: 'ID', field: 'caso_id', align: 'left' },
      { name: 'resultado_previsto', label: 'Resultado', field: 'resultado_previsto', align: 'center' },
      { name: 'valor_estimado', label: 'Valor', field: 'valor_estimado', align: 'right' },
      { name: 'tempo_estimado_dias', label: 'Tempo', field: 'tempo_estimado_dias', align: 'center' },
      { name: 'confianca_predicao', label: 'Confiança', field: 'confianca_predicao', align: 'center' }
    ]

    const formatCurrency = (value) => {
      return new Intl.NumberFormat('pt-BR', {
        style: 'currency',
        currency: 'BRL'
      }).format(value)
    }

    const getResultColor = (resultado, isProgress = false) => {
      const colors = {
        'Procedente': isProgress ? 'positive' : 'text-positive',
        'Improcedente': isProgress ? 'negative' : 'text-negative',
        'Parcialmente Procedente': isProgress ? 'warning' : 'text-warning'
      }
      return colors[resultado] || (isProgress ? 'grey' : 'text-grey')
    }

    const addCase = () => {
      editingIndex.value = -1
      Object.keys(dialogForm).forEach(key => {
        if (key === 'tem_advogado') {
          dialogForm[key] = true
        } else if (typeof dialogForm[key] === 'number') {
          dialogForm[key] = key === 'tempo_servico_meses' ? 24 : key === 'salario_base' ? 3000 : null
        } else {
          dialogForm[key] = ['vara', 'magistrado', 'complexidade', 'historico_empresa'].includes(key) 
            ? (key === 'vara' ? 'Vara 1ª' : key === 'magistrado' ? 'Juiz 1' : key === 'complexidade' ? 'Média' : 'Regular')
            : ''
        }
      })
      showCaseDialog.value = true
    }

    const editCase = (index) => {
      editingIndex.value = index
      Object.assign(dialogForm, cases.value[index])
      showCaseDialog.value = true
    }

    const saveCaseDialog = () => {
      if (editingIndex.value >= 0) {
        cases.value[editingIndex.value] = { ...dialogForm }
      } else {
        cases.value.push({ ...dialogForm })
      }
      showCaseDialog.value = false
    }

    const removeCase = (index) => {
      cases.value.splice(index, 1)
    }

    const generateExamples = () => {
      const examples = [
        {
          tipo_acao: 'Horas Extras',
          setor_empresa: 'Comércio',
          porte_empresa: 'Pequena',
          vara: 'Vara 1ª',
          magistrado: 'Juiz 1',
          tempo_servico_meses: 36,
          salario_base: 2500,
          valor_causa: 12000,
          complexidade: 'Baixa',
          tem_advogado: true,
          historico_empresa: 'Regular'
        },
        {
          tipo_acao: 'FGTS',
          setor_empresa: 'Indústria',
          porte_empresa: 'Média',
          vara: 'Vara 2ª',
          magistrado: 'Juiz 3',
          tempo_servico_meses: 48,
          salario_base: 4000,
          valor_causa: 20000,
          complexidade: 'Média',
          tem_advogado: true,
          historico_empresa: 'Bom'
        },
        {
          tipo_acao: 'Dano Moral',
          setor_empresa: 'Serviços',
          porte_empresa: 'Grande',
          vara: 'Vara 3ª',
          magistrado: 'Juiz 5',
          tempo_servico_meses: 24,
          salario_base: 6000,
          valor_causa: 50000,
          complexidade: 'Alta',
          tem_advogado: true,
          historico_empresa: 'Ruim'
        }
      ]
      
      cases.value.push(...examples)
      
      $q.notify({
        type: 'positive',
        message: 'Casos de exemplo adicionados!',
        icon: 'check_circle'
      })
    }

    const clearAll = () => {
      cases.value = []
      batchResults.value = null
    }

    const analyzeBatch = async () => {
      try {
        batchResults.value = await store.makeBatchPrediction(cases.value)
        
        $q.notify({
          type: 'positive',
          message: 'Análise em lote concluída!',
          icon: 'check_circle'
        })
      } catch (error) {
        $q.notify({
          type: 'negative',
          message: 'Erro na análise: ' + error.message,
          icon: 'error'
        })
      }
    }

    const exportResults = () => {
      if (!batchResults.value) return

      const csvContent = [
        ['ID', 'Resultado Previsto', 'Valor Estimado', 'Tempo Estimado (dias)', 'Confiança (%)'].join(','),
        ...batchResults.value.predicoes
          .filter(p => p.success)
          .map(p => [
            p.caso_id,
            p.resultado_previsto,
            p.valor_estimado.toFixed(2),
            p.tempo_estimado_dias,
            p.confianca_predicao.toFixed(1)
          ].join(','))
      ].join('\n')

      const blob = new Blob([csvContent], { type: 'text/csv' })
      const url = URL.createObjectURL(blob)
      const a = document.createElement('a')
      a.href = url
      a.download = 'resultados_analise_lote.csv'
      a.click()
      URL.revokeObjectURL(url)
    }

    const shareResults = () => {
      if (!batchResults.value) return

      const summary = `
Análise em Lote - MVP Jurimetria TRT 18

Total de casos: ${batchResults.value.total_casos}
Taxa de sucesso estimada: ${batchResults.value.resumo.taxa_sucesso_estimada.toFixed(1)}%
Valor total estimado: ${formatCurrency(batchResults.value.resumo.valor_total_estimado)}
Tempo médio estimado: ${Math.round(batchResults.value.resumo.tempo_medio_estimado)} dias
      `.trim()

      navigator.clipboard.writeText(summary).then(() => {
        $q.notify({
          type: 'positive',
          message: 'Resumo copiado para a área de transferência!',
          icon: 'content_copy'
        })
      })
    }

    const downloadTemplate = () => {
      const template = [
        ['tipo_acao', 'setor_empresa', 'porte_empresa', 'vara', 'magistrado', 'tempo_servico_meses', 'salario_base', 'valor_causa', 'complexidade', 'tem_advogado', 'historico_empresa'].join(','),
        ['Horas Extras', 'Comércio', 'Pequena', 'Vara 1ª', 'Juiz 1', '36', '2500', '12000', 'Baixa', 'true', 'Regular'].join(',')
      ].join('\n')

      const blob = new Blob([template], { type: 'text/csv' })
      const url = URL.createObjectURL(blob)
      const a = document.createElement('a')
      a.href = url
      a.download = 'template_casos.csv'
      a.click()
      URL.revokeObjectURL(url)
    }

    const processCsvFile = (file) => {
      if (!file) return

      const reader = new FileReader()
      reader.onload = (e) => {
        try {
          const csv = e.target.result
          const lines = csv.split('\n')
          const headers = lines[0].split(',').map(h => h.trim())
          
          const newCases = []
          for (let i = 1; i < lines.length; i++) {
            if (lines[i].trim()) {
              const values = lines[i].split(',').map(v => v.trim())
              const caso = {}
              
              headers.forEach((header, index) => {
                if (values[index]) {
                  if (header === 'tem_advogado') {
                    caso[header] = values[index].toLowerCase() === 'true'
                  } else if (['tempo_servico_meses', 'salario_base', 'valor_causa'].includes(header)) {
                    caso[header] = parseFloat(values[index])
                  } else {
                    caso[header] = values[index]
                  }
                }
              })
              
              newCases.push(caso)
            }
          }
          
          cases.value.push(...newCases)
          csvError.value = ''
          
          $q.notify({
            type: 'positive',
            message: `${newCases.length} casos importados com sucesso!`,
            icon: 'check_circle'
          })
        } catch (error) {
          csvError.value = 'Erro ao processar arquivo CSV: ' + error.message
        }
      }
      reader.readAsText(file)
    }

    onMounted(async () => {
      try {
        options.value = await store.fetchOptions()
      } catch (error) {
        $q.notify({
          type: 'negative',
          message: 'Erro ao carregar opções',
          icon: 'error'
        })
      }
    })

    return {
      store,
      inputMethod,
      cases,
      batchResults,
      options,
      csvFile,
      csvError,
      showCaseDialog,
      editingIndex,
      dialogForm,
      tableColumns,
      formatCurrency,
      getResultColor,
      addCase,
      editCase,
      saveCaseDialog,
      removeCase,
      generateExamples,
      clearAll,
      analyzeBatch,
      exportResults,
      shareResults,
      downloadTemplate,
      processCsvFile
    }
  }
}
</script>

