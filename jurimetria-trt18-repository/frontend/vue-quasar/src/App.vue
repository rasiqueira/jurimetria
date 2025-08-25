<template>
  <q-app>
    <q-layout view="lHh Lpr lFf">
      <!-- Header -->
      <q-header elevated class="bg-primary text-white">
        <q-toolbar>
          <q-btn
            flat
            dense
            round
            icon="menu"
            aria-label="Menu"
            @click="toggleLeftDrawer"
          />

          <q-toolbar-title class="text-weight-bold">
            <q-icon name="gavel" class="q-mr-sm" />
            MVP Jurimetria TRT 18
          </q-toolbar-title>

          <q-space />

          <q-btn
            flat
            round
            dense
            icon="info"
            @click="showInfo"
          >
            <q-tooltip>Sobre o sistema</q-tooltip>
          </q-btn>
        </q-toolbar>
      </q-header>

      <!-- Left Drawer -->
      <q-drawer
        v-model="leftDrawerOpen"
        show-if-above
        bordered
        class="bg-grey-1"
      >
        <q-list>
          <q-item-label header class="text-primary text-weight-bold">
            <q-icon name="analytics" class="q-mr-sm" />
            Navegação
          </q-item-label>

          <q-item
            clickable
            v-ripple
            :to="{ name: 'dashboard' }"
            exact-active-class="bg-primary text-white"
          >
            <q-item-section avatar>
              <q-icon name="dashboard" />
            </q-item-section>
            <q-item-section>
              <q-item-label>Dashboard</q-item-label>
              <q-item-label caption>Visão geral e estatísticas</q-item-label>
            </q-item-section>
          </q-item>

          <q-item
            clickable
            v-ripple
            :to="{ name: 'predicao' }"
            exact-active-class="bg-primary text-white"
          >
            <q-item-section avatar>
              <q-icon name="psychology" />
            </q-item-section>
            <q-item-section>
              <q-item-label>Predição Individual</q-item-label>
              <q-item-label caption>Análise de caso único</q-item-label>
            </q-item-section>
          </q-item>

          <q-item
            clickable
            v-ripple
            :to="{ name: 'batch' }"
            exact-active-class="bg-primary text-white"
          >
            <q-item-section avatar>
              <q-icon name="batch_prediction" />
            </q-item-section>
            <q-item-section>
              <q-item-label>Análise em Lote</q-item-label>
              <q-item-label caption>Múltiplos casos</q-item-label>
            </q-item-section>
          </q-item>

          <q-item
            clickable
            v-ripple
            :to="{ name: 'analytics' }"
            exact-active-class="bg-primary text-white"
          >
            <q-item-section avatar>
              <q-icon name="trending_up" />
            </q-item-section>
            <q-item-section>
              <q-item-label>Analytics</q-item-label>
              <q-item-label caption>Tendências e insights</q-item-label>
            </q-item-section>
          </q-item>

          <q-separator class="q-my-md" />

          <q-item
            clickable
            v-ripple
            @click="openAPI"
          >
            <q-item-section avatar>
              <q-icon name="api" />
            </q-item-section>
            <q-item-section>
              <q-item-label>Documentação API</q-item-label>
              <q-item-label caption>Swagger/OpenAPI</q-item-label>
            </q-item-section>
          </q-item>
        </q-list>
      </q-drawer>

      <!-- Main Content -->
      <q-page-container>
        <router-view />
      </q-page-container>

      <!-- Footer -->
      <q-footer elevated class="bg-grey-8 text-white">
        <q-toolbar class="justify-center">
          <q-toolbar-title class="text-center">
            <div class="text-caption">
              MVP Jurimetria TRT 18 - Sistema de IA para Predição de Julgamentos Trabalhistas
            </div>
            <div class="text-caption text-grey-4">
              Desenvolvido para otimização de estratégias jurídicas e gestão de riscos
            </div>
          </q-toolbar-title>
        </q-toolbar>
      </q-footer>
    </q-layout>
  </q-app>
</template>

<script>
import { ref } from 'vue'
import { useQuasar } from 'quasar'

export default {
  name: 'App',
  setup() {
    const $q = useQuasar()
    const leftDrawerOpen = ref(false)

    const toggleLeftDrawer = () => {
      leftDrawerOpen.value = !leftDrawerOpen.value
    }

    const showInfo = () => {
      $q.dialog({
        title: 'MVP Jurimetria TRT 18',
        message: `
          <div class="text-body1">
            <p><strong>Sistema de IA para Predição de Julgamentos Trabalhistas</strong></p>
            <p>Este MVP utiliza machine learning para prever resultados de processos trabalhistas no TRT 18, incluindo:</p>
            <ul>
              <li>Probabilidade de procedência</li>
              <li>Valor estimado a ser concedido</li>
              <li>Tempo de tramitação</li>
              <li>Chance de liberação provisória</li>
            </ul>
            <p><strong>Benefícios:</strong></p>
            <ul>
              <li>Redução de custos processuais</li>
              <li>Melhor gestão de riscos</li>
              <li>Estratégias jurídicas baseadas em dados</li>
              <li>Otimização de recursos</li>
            </ul>
          </div>
        `,
        html: true,
        ok: 'Entendi'
      })
    }

    const openAPI = () => {
      window.open('http://localhost:8000/docs', '_blank')
    }

    return {
      leftDrawerOpen,
      toggleLeftDrawer,
      showInfo,
      openAPI
    }
  }
}
</script>

<style>
.q-layout {
  min-height: 100vh;
}
</style>

