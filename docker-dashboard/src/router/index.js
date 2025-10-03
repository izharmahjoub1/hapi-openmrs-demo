import { createRouter, createWebHistory } from 'vue-router'
import Dashboard from '@/views/Dashboard.vue'
import Networks from '@/views/Networks.vue'
import Containers from '@/views/Containers.vue'
import FhirIntegration from '@/views/FhirIntegration.vue'
import Logs from '@/views/Logs.vue'

const routes = [
  {
    path: '/',
    name: 'Dashboard',
    component: Dashboard
  },
  {
    path: '/networks',
    name: 'Networks',
    component: Networks
  },
  {
    path: '/containers',
    name: 'Containers',
    component: Containers
  },
  {
    path: '/fhir',
    name: 'FhirIntegration',
    component: FhirIntegration
  },
  {
    path: '/logs',
    name: 'Logs',
    component: Logs
  }
]

const router = createRouter({
  history: createWebHistory(process.env.BASE_URL),
  routes
})

export default router
