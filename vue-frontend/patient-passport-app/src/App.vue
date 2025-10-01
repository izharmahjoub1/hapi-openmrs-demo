<template>
  <div id="app" class="min-h-screen bg-gray-50">
    <transition name="fade">
      <div v-if="toast.show" :class="['fixed top-4 right-4 z-50 px-4 py-3 rounded shadow', toast.type==='error' ? 'bg-red-600 text-white' : 'bg-green-600 text-white']">
        {{ toast.message }}
      </div>
    </transition>
    <!-- Navigation Header -->
    <nav class="bg-white shadow-sm border-b border-gray-200">
      <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div class="flex justify-between h-16">
          <div class="flex items-center">
            <router-link to="/" class="flex items-center">
              <div class="flex-shrink-0">
                <h1 class="text-xl font-bold text-primary-600">
                  International Patient Passport
                </h1>
              </div>
            </router-link>
          </div>
          <div class="flex items-center space-x-6">
            <router-link to="/" class="text-sm text-gray-600 hover:text-gray-900">
              Patient List
            </router-link>
            <router-link to="/wallet" class="text-sm text-gray-600 hover:text-gray-900">
              Digital Health Wallet
            </router-link>
            <span class="text-sm text-gray-500">
              FHIR IPS Compliant
            </span>
          </div>
        </div>
      </div>
    </nav>

    <!-- Main Content -->
    <main class="max-w-7xl mx-auto py-6 sm:px-6 lg:px-8">
      <router-view />
    </main>

    <!-- Footer -->
    <footer class="bg-white border-t border-gray-200 mt-12">
      <div class="max-w-7xl mx-auto py-4 px-4 sm:px-6 lg:px-8">
        <p class="text-center text-sm text-gray-500">
          International Patient Passport - FHIR IPS Profile Implementation
        </p>
      </div>
    </footer>
  </div>
</template>

<script>
export default {
  name: 'App',
  data() {
    return {
      toast: { show: false, message: '', type: 'success' }
    }
  },
  created() {
    window.$toast = ({ message, type = 'success', duration = 2500 }) => {
      this.toast = { show: true, message, type }
      clearTimeout(this._toastTimer)
      this._toastTimer = setTimeout(() => {
        this.toast.show = false
      }, duration)
    }
  },
  beforeUnmount() {
    clearTimeout(this._toastTimer)
  }
}
</script>

<style>
.fade-enter-active, .fade-leave-active { transition: opacity .2s; }
.fade-enter-from, .fade-leave-to { opacity: 0; }
</style>
