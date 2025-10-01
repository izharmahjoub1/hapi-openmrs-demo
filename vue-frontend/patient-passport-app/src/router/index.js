import { createRouter, createWebHistory } from 'vue-router'
import Home from '../views/Home.vue'
import PatientPassport from '../views/PatientPassport.vue'
import DigitalHealthWallet from '../views/DigitalHealthWallet.vue'
import CertificateView from '../views/CertificateView.vue'

const routes = [
  {
    path: '/',
    name: 'Home',
    component: Home
  },
  {
    path: '/patient/:id',
    name: 'PatientPassport',
    component: PatientPassport,
    props: true
  },
  {
    path: '/wallet',
    name: 'DigitalHealthWallet',
    component: DigitalHealthWallet
  },
  {
    path: '/certificate/:id',
    name: 'CertificateView',
    component: CertificateView,
    props: true
  }
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

export default router
