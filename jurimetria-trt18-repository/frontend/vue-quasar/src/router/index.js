import { createRouter, createWebHistory } from 'vue-router'
import Dashboard from '../views/Dashboard.vue'
import Predicao from '../views/Predicao.vue'
import BatchAnalysis from '../views/BatchAnalysis.vue'
import Analytics from '../views/Analytics.vue'

const routes = [
  {
    path: '/',
    redirect: '/dashboard'
  },
  {
    path: '/dashboard',
    name: 'dashboard',
    component: Dashboard
  },
  {
    path: '/predicao',
    name: 'predicao',
    component: Predicao
  },
  {
    path: '/batch',
    name: 'batch',
    component: BatchAnalysis
  },
  {
    path: '/analytics',
    name: 'analytics',
    component: Analytics
  }
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

export default router

