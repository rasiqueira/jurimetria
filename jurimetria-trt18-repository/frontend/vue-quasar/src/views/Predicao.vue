<template>
  <q-page class="q-pa-md">
    <!-- Header -->
    <div class="row q-mb-lg">
      <div class="col">
        <h4 class="text-primary q-my-none">
          <q-icon name="psychology" class="q-mr-sm" />
          Predição Individual
        </h4>
        <p class="text-grey-7 q-mb-none">
          Análise preditiva para um caso trabalhista específico
        </p>
      </div>
    </div>

    <div class="row q-gutter-lg">
      <!-- Formulário -->
      <div class="col-12 col-md-6">
        <q-card>
          <q-card-section>
            <div class="text-h6 text-primary q-mb-md">
              <q-icon name="edit" class="q-mr-sm" />
              Dados do Caso
            </div>

            <q-form @submit="onSubmit" class="q-gutter-md">
              <!-- Tipo de Ação -->
              <q-select
                v-model="form.tipo_acao"
                :options="options?.tipos_acao || []"
                label="Tipo de Ação Trabalhista"
                outlined
                :rules="[val => !!val || 'Campo obrigatório']"
                :loading="store.isLoading"
              >
                <template v-slot:prepend>
                  <q-icon name="gavel" />
                </template>
              </q-select>

              <!-- Setor da Empresa -->
              <q-select
                v-model="form.setor_empresa"
                :options="options?.setores_empresa || []"
                label="Setor da Empresa"
                outlined
                :rules="[val => !!val || 'Campo obrigatório']"
                :loading="store.isLoading"
              >
                <template v-slot:prepend>
                  <q-icon name="business" />
                </template>
              </q-select>

              <!-- Porte da Empresa -->
              <q-select
                v-model="form.porte_empresa"
                :options="options?.portes_empresa || []"
                label="Porte da Empresa"
                outlined
                :rules="[val => !!val || 'Campo obrigatório']"
                :loading="store.isLoading"
              >
                <template v-slot:prepend>
                  <q-icon name="business_center" />
                </template>
              </q-select>

              <!-- Vara -->
              <q-select
                v-model="form.vara"
                :options="options?.varas || []"
                label="Vara do Trabalho"
                outlined
                :rules="[val => !!val || 'Campo obrigatório']"
                :loading="store.isLoading"
              >
                <template v-slot:prepend>
                  <q-icon name="account_balance" />
                </template>
              </q-select>

              <!-- Magistrado -->
              <q-select
                v-model="form.magistrado"
                :options="options?.magistrados || []"
                label="Magistrado"
                outlined
                :rules="[val => !!val || 'Campo obrigatório']"
                :loading="store.isLoading"
              >
                <template v-slot:prepend>
                  <q-icon name="person" />
                </template>
              </q-select>

              <!-- Tempo de Serviço -->
              <q-input
                v-model.number="form.tempo_servico_meses"
                type="number"
                label="Tempo de Serviço (meses)"
                outlined
                :rules="[
                  val => !!val || 'Campo obrigatório',
                  val => val > 0 || 'Deve ser maior que 0',
                  val => val <= 600 || 'Máximo 600 meses'
                ]"
              >
                <template v-slot:prepend>
                  <q-icon name="schedule" />
                </template>
              </q-input>

              <!-- Salário Base -->
              <q-input
                v-model.number="form.salario_base"
                type="number"
                label="Salário Base (R$)"
                outlined
                :rules="[
                  val => !!val || 'Campo obrigatório',
                  val => val >= 1000 || 'Mínimo R$ 1.000',
                  val => val <= 100000 || 'Máximo R$ 100.000'
                ]"
              >
                <template v-slot:prepend>
                  <q-icon name="attach_money" />
                </template>
              </q-input>

              <!-- Valor da Causa -->
              <q-input
                v-model.number="form.valor_causa"
                type="number"
                label="Valor da Causa (R$)"
                outlined
                :rules="[
                  val => !!val || 'Campo obrigatório',
                  val => val >= 1000 || 'Mínimo R$ 1.000',
                  val => val <= 1000000 || 'Máximo R$ 1.000.000'
                ]"
              >
                <template v-slot:prepend>
                  <q-icon name="monetization_on" />
                </template>
              </q-input>

              <!-- Complexidade -->
              <q-select
                v-model="form.complexidade"
                :options="options?.complexidades || []"
                label="Complexidade do Caso"
                outlined
                :rules="[val => !!val || 'Campo obrigatório']"
                :loading="store.isLoading"
              >
                <template v-slot:prepend>
                  <q-icon name="settings" />
                </template>
              </q-select>

              <!-- Tem Advogado -->
              <q-toggle
                v-model="form.tem_advogado"
                label="Trabalhador tem advogado"
                color="primary"
              />

              <!-- Histórico da Empresa -->
              <q-select
                v-model="form.historico_empresa"
                :options="options?.historicos_empresa || []"
                label="Histórico da Empresa"
                outlined
                :rules="[val => !!val || 'Campo obrigatório']"
                :loading="store.isLoading"
              >
                <template v-slot:prepend>
                  <q-icon name="history" />
                </template>
              </q-select>

              <!-- Botões -->
              <div class="row q-gutter-sm q-mt-lg">
                <q-btn
                  type="submit"
                  color="primary"
                  icon="psychology"
                  label="Fazer Predição"
                  :loading="store.isLoading"
                  size="lg"
                />
                <q-btn
                  color="grey"
                  icon="clear"
                  label="Limpar"
                  @click="clearForm"
                  outline
                />
              </div>
            </q-form>
          </q-card-section>
        </q-card>
      </div>

      <!-- Resultado -->
      <div class="col-12 col-md-6">
        <!-- Resultado da Predição -->
        <q-card v-if="prediction" class="q-mb-md">
          <q-card-section>
            <div class="text-h6 text-primary q-mb-md">
              <q-icon name="analytics" class="q-mr-sm" />
              Resultado da Predição
            </div>

            <!-- Resultado Principal -->
            <div class="text-center q-mb-lg">
              <div class="text-h4 text-weight-bold" :class="getResultColor(prediction.resultado_previsto)">
                {{ prediction.resultado_previsto }}
              </div>
              <div class="text-caption text-grey-7">Resultado Previsto</div>
            </div>

            <!-- Métricas -->
            <div class="row q-gutter-md q-mb-md">
              <div class="col">
                <q-card class="bg-positive text-white">
                  <q-card-section class="text-center">
                    <div class="text-h6">{{ formatCurrency(prediction.valor_estimado) }}</div>
                    <div class="text-caption">Valor Estimado</div>
                  </q-card-section>
                </q-card>
              </div>
              <div class="col">
                <q-card class="bg-info text-white">
                  <q-card-section class="text-center">
                    <div class="text-h6">{{ prediction.tempo_estimado_dias }} dias</div>
                    <div class="text-caption">Tempo Estimado</div>
                  </q-card-section>
                </q-card>
              </div>
            </div>

            <!-- Probabilidades -->
            <div class="q-mb-md">
              <div class="text-subtitle1 q-mb-sm">Probabilidades por Resultado:</div>
              <div v-for="(prob, resultado) in prediction.probabilidades" :key="resultado" class="q-mb-sm">
                <div class="row items-center">
                  <div class="col-4 text-body2">{{ resultado }}</div>
                  <div class="col-6">
                    <q-linear-progress
                      :value="prob"
                      :color="getResultColor(resultado, true)"
                      size="12px"
                      rounded
                    />
                  </div>
                  <div class="col-2 text-right text-body2">{{ (prob * 100).toFixed(1) }}%</div>
                </div>
              </div>
            </div>

            <!-- Liberação Provisória -->
            <q-card class="bg-grey-1">
              <q-card-section>
                <div class="row items-center">
                  <div class="col">
                    <div class="text-body1">Probabilidade de Liberação Provisória</div>
                    <div class="text-caption text-grey-7">Chance de liberação antecipada de valores</div>
                  </div>
                  <div class="col-auto">
                    <q-circular-progress
                      :value="prediction.probabilidade_liberacao_provisoria"
                      size="60px"
                      :thickness="0.15"
                      color="primary"
                      track-color="grey-3"
                      show-value
                      class="text-primary"
                    >
                      {{ (prediction.probabilidade_liberacao_provisoria * 100).toFixed(0) }}%
                    </q-circular-progress>
                  </div>
                </div>
              </q-card-section>
            </q-card>

            <!-- Confiança -->
            <div class="q-mt-md">
              <div class="text-body2 text-grey-7">
                Confiança da Predição: 
                <span class="text-weight-bold">{{ prediction.confianca_predicao.toFixed(1) }}%</span>
              </div>
            </div>
          </q-card-section>
        </q-card>

        <!-- Avaliação de Risco Rápida -->
        <q-card v-if="form.tipo_acao && form.setor_empresa && form.porte_empresa && form.valor_causa">
          <q-card-section>
            <div class="text-h6 text-primary q-mb-md">
              <q-icon name="security" class="q-mr-sm" />
              Avaliação de Risco Rápida
            </div>
            
            <div v-if="riskAssessment">
              <div class="row items-center q-mb-md">
                <div class="col">
                  <div class="text-h6" :class="`text-${riskAssessment.cor}`">
                    <q-icon :name="getRiskIcon(riskAssessment.risco)" class="q-mr-sm" />
                    Risco {{ riskAssessment.risco }}
                  </div>
                </div>
                <div class="col-auto">
                  <q-chip :color="riskAssessment.cor" text-color="white" size="lg">
                    {{ riskAssessment.taxa_sucesso }}% sucesso
                  </q-chip>
                </div>
              </div>
              
              <div class="text-body2 text-grey-7 q-mb-sm">
                {{ riskAssessment.recomendacao }}
              </div>
              
              <div class="text-caption text-grey-6">
                Baseado em {{ riskAssessment.casos_similares }} casos similares
              </div>
            </div>
            
            <div v-else class="text-center q-py-md">
              <q-spinner size="24px" color="primary" />
              <div class="text-caption text-grey-7 q-mt-sm">Calculando risco...</div>
            </div>
          </q-card-section>
        </q-card>

        <!-- Dicas -->
        <q-card class="bg-blue-1">
          <q-card-section>
            <div class="text-h6 text-primary q-mb-md">
              <q-icon name="tips_and_updates" class="q-mr-sm" />
              Dicas para Melhor Predição
            </div>
            <q-list>
              <q-item>
                <q-item-section avatar>
                  <q-icon name="check" color="positive" />
                </q-item-section>
                <q-item-section>
                  <q-item-label caption>Preencha todos os campos com dados precisos</q-item-label>
                </q-item-section>
              </q-item>
              <q-item>
                <q-item-section avatar>
                  <q-icon name="check" color="positive" />
                </q-item-section>
                <q-item-section>
                  <q-item-label caption>Valores da causa devem ser realistas</q-item-label>
                </q-item-section>
              </q-item>
              <q-item>
                <q-item-section avatar>
                  <q-icon name="check" color="positive" />
                </q-item-section>
                <q-item-section>
                  <q-item-label caption>Considere o histórico específico da empresa</q-item-label>
                </q-item-section>
              </q-item>
            </q-list>
          </q-card-section>
        </q-card>
      </div>
    </div>
  </q-page>
</template>

<script>
import { ref, reactive, onMounted, watch } from 'vue'
import { useJurimetriaStore } from '../stores/jurimetria'
import { useQuasar } from 'quasar'

export default {
  name: 'Predicao',
  setup() {
    const $q = useQuasar()
    const store = useJurimetriaStore()
    
    const form = reactive({
      tipo_acao: '',
      setor_empresa: '',
      porte_empresa: '',
      vara: '',
      magistrado: '',
      tempo_servico_meses: null,
      salario_base: null,
      valor_causa: null,
      complexidade: '',
      tem_advogado: true,
      historico_empresa: ''
    })
    
    const prediction = ref(null)
    const riskAssessment = ref(null)
    const options = ref(null)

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

    const getRiskIcon = (risco) => {
      const icons = {
        'Baixo': 'check_circle',
        'Médio': 'warning',
        'Alto': 'error',
        'Indeterminado': 'help'
      }
      return icons[risco] || 'help'
    }

    const onSubmit = async () => {
      try {
        prediction.value = await store.makePrediction(form)
        
        $q.notify({
          type: 'positive',
          message: 'Predição realizada com sucesso!',
          icon: 'check_circle'
        })
      } catch (error) {
        $q.notify({
          type: 'negative',
          message: 'Erro ao fazer predição: ' + error.message,
          icon: 'error'
        })
      }
    }

    const clearForm = () => {
      Object.keys(form).forEach(key => {
        if (typeof form[key] === 'boolean') {
          form[key] = true
        } else {
          form[key] = key === 'tem_advogado' ? true : (typeof form[key] === 'number' ? null : '')
        }
      })
      prediction.value = null
      riskAssessment.value = null
    }

    const updateRiskAssessment = async () => {
      if (form.tipo_acao && form.setor_empresa && form.porte_empresa && form.valor_causa) {
        try {
          riskAssessment.value = await store.getRiskAssessment({
            tipo_acao: form.tipo_acao,
            setor_empresa: form.setor_empresa,
            porte_empresa: form.porte_empresa,
            valor_causa: form.valor_causa
          })
        } catch (error) {
          console.error('Erro ao calcular risco:', error)
        }
      } else {
        riskAssessment.value = null
      }
    }

    // Watch para atualizar avaliação de risco
    watch([
      () => form.tipo_acao,
      () => form.setor_empresa,
      () => form.porte_empresa,
      () => form.valor_causa
    ], updateRiskAssessment, { deep: true })

    onMounted(async () => {
      try {
        options.value = await store.fetchOptions()
      } catch (error) {
        $q.notify({
          type: 'negative',
          message: 'Erro ao carregar opções do formulário',
          icon: 'error'
        })
      }
    })

    return {
      store,
      form,
      prediction,
      riskAssessment,
      options,
      formatCurrency,
      getResultColor,
      getRiskIcon,
      onSubmit,
      clearForm
    }
  }
}
</script>

