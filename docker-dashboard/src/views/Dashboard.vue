<template>
  <div class="dashboard">
    <!-- Dashboard Header -->
    <div class="row mb-4">
      <div class="col-12">
        <div class="d-flex justify-content-between align-items-center">
          <h1 class="h3 mb-0">Docker Networks Dashboard</h1>
          <div class="d-flex gap-2">
            <button 
              class="btn btn-outline-primary btn-sm"
              @click="refreshAll"
              :disabled="loading"
            >
              <i class="bi bi-arrow-clockwise"></i> Refresh All
            </button>
            <div class="form-check form-switch">
              <input 
                class="form-check-input" 
                type="checkbox" 
                id="autoRefresh"
                v-model="autoRefresh"
                @change="toggleAutoRefresh"
              >
              <label class="form-check-label" for="autoRefresh">
                Auto Refresh
              </label>
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- Quick Stats -->
    <div class="row mb-4">
      <div class="col-md-3">
        <div class="card bg-primary text-white">
          <div class="card-body">
            <div class="d-flex justify-content-between">
              <div>
                <h6 class="card-title">Networks</h6>
                <h3 class="mb-0">{{ networks.length }}</h3>
              </div>
              <div class="align-self-center">
                <i class="bi bi-diagram-3 fs-1"></i>
              </div>
            </div>
          </div>
        </div>
      </div>
      
      <div class="col-md-3">
        <div class="card bg-success text-white">
          <div class="card-body">
            <div class="d-flex justify-content-between">
              <div>
                <h6 class="card-title">Containers</h6>
                <h3 class="mb-0">{{ containers.length }}</h3>
              </div>
              <div class="align-self-center">
                <i class="bi bi-box fs-1"></i>
              </div>
            </div>
          </div>
        </div>
      </div>
      
      <div class="col-md-3">
        <div class="card bg-info text-white">
          <div class="card-body">
            <div class="d-flex justify-content-between">
              <div>
                <h6 class="card-title">FHIR Endpoints</h6>
                <h3 class="mb-0">{{ fhirEndpoints.length }}</h3>
              </div>
              <div class="align-self-center">
                <i class="bi bi-heart-pulse fs-1"></i>
              </div>
            </div>
          </div>
        </div>
      </div>
      
      <div class="col-md-3">
        <div class="card" :class="globalHealthCardClass">
          <div class="card-body text-white">
            <div class="d-flex justify-content-between">
              <div>
                <h6 class="card-title">Global Health</h6>
                <h3 class="mb-0">{{ globalHealthStatus }}</h3>
              </div>
              <div class="align-self-center">
                <i class="bi bi-shield-check fs-1"></i>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- Networks Overview -->
    <div class="row">
      <div class="col-12">
        <div class="card">
          <div class="card-header d-flex justify-content-between align-items-center">
            <h5 class="mb-0">Networks Overview</h5>
            <button 
              class="btn btn-outline-primary btn-sm"
              @click="fetchNetworks"
              :disabled="loading"
            >
              <i class="bi bi-arrow-clockwise"></i> Refresh
            </button>
          </div>
          <div class="card-body">
            <div class="row">
              <div 
                v-for="network in networks" 
                :key="network.name"
                class="col-md-6 col-lg-3 mb-3"
              >
                <NetworkCard 
                  :network="network"
                  :containers="getContainersForNetwork(network.name)"
                  :health="getNetworkHealth(network.name)"
                  @refresh="fetchContainers"
                />
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- Recent Activity -->
    <div class="row mt-4">
      <div class="col-md-8">
        <div class="card">
          <div class="card-header">
            <h5 class="mb-0">Recent Activity</h5>
          </div>
          <div class="card-body">
            <div class="list-group list-group-flush">
              <div 
                v-for="log in recentLogs" 
                :key="log.id"
                class="list-group-item d-flex justify-content-between align-items-start"
              >
                <div class="ms-2 me-auto">
                  <div class="fw-bold">{{ log.action.replace(/_/g, ' ').toUpperCase() }}</div>
                  {{ log.message }}
                </div>
                <small class="text-muted">{{ formatTime(log.timestamp) }}</small>
              </div>
            </div>
          </div>
        </div>
      </div>
      
      <div class="col-md-4">
        <div class="card">
          <div class="card-header">
            <h5 class="mb-0">Quick Actions</h5>
          </div>
          <div class="card-body">
            <div class="d-grid gap-2">
              <button 
                class="btn btn-outline-primary"
                @click="scanFhirEndpoints"
                :disabled="loading"
              >
                <i class="bi bi-search"></i> Scan FHIR Endpoints
              </button>
              <button 
                class="btn btn-outline-success"
                @click="syncOpenmrsToFhir"
                :disabled="loading"
              >
                <i class="bi bi-arrow-right"></i> Sync OpenMRS → FHIR
              </button>
              <button 
                class="btn btn-outline-info"
                @click="syncFhirToOpenmrs"
                :disabled="loading"
              >
                <i class="bi bi-arrow-left"></i> Sync FHIR → OpenMRS
              </button>
              <button 
                class="btn btn-outline-warning"
                @click="restartAllContainers"
                :disabled="loading"
              >
                <i class="bi bi-arrow-clockwise"></i> Restart All Containers
              </button>
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- Loading Overlay -->
    <div v-if="loading" class="position-fixed top-0 start-0 w-100 h-100 d-flex justify-content-center align-items-center" style="background: rgba(0,0,0,0.5); z-index: 9999;">
      <div class="spinner-border text-primary" role="status">
        <span class="visually-hidden">Loading...</span>
      </div>
    </div>
  </div>
</template>

<script>
import { mapGetters, mapActions } from 'vuex'
import NetworkCard from '@/components/NetworkCard.vue'
import moment from 'moment'

export default {
  name: 'Dashboard',
  components: {
    NetworkCard
  },
  computed: {
    ...mapGetters([
      'networks', 
      'containers', 
      'fhirEndpoints', 
      'logs', 
      'globalHealth', 
      'autoRefresh',
      'loading'
    ]),
    
    globalHealthCardClass() {
      switch (this.globalHealth) {
        case 'healthy': return 'bg-success'
        case 'warning': return 'bg-warning'
        case 'unhealthy': return 'bg-danger'
        default: return 'bg-secondary'
      }
    },
    
    globalHealthStatus() {
      switch (this.globalHealth) {
        case 'healthy': return 'Healthy'
        case 'warning': return 'Warning'
        case 'unhealthy': return 'Unhealthy'
        default: return 'Unknown'
      }
    },
    
    recentLogs() {
      return this.logs.slice(0, 5)
    }
  },
  
  methods: {
    ...mapActions([
      'fetchNetworks',
      'fetchContainers',
      'fetchFhirEndpoints',
      'fetchGlobalHealth',
      'toggleAutoRefresh',
      'syncFhir'
    ]),
    
    getContainersForNetwork(networkName) {
      return this.containers.filter(container => container.network === networkName)
    },
    
    getNetworkHealth(networkName) {
      const networkContainers = this.getContainersForNetwork(networkName)
      if (networkContainers.length === 0) return 'unknown'
      
      const healthyContainers = networkContainers.filter(c => c.health === 'healthy').length
      const totalContainers = networkContainers.length
      
      if (healthyContainers === totalContainers) return 'healthy'
      if (healthyContainers > 0) return 'warning'
      return 'unhealthy'
    },
    
    formatTime(timestamp) {
      return moment(timestamp).fromNow()
    },
    
    async refreshAll() {
      await Promise.all([
        this.fetchNetworks(),
        this.fetchContainers(),
        this.fetchFhirEndpoints(),
        this.fetchGlobalHealth()
      ])
    },
    
    async scanFhirEndpoints() {
      await this.fetchFhirEndpoints()
    },
    
    async syncOpenmrsToFhir() {
      await this.syncFhir({ source: 'openmrs', target: 'fhir' })
    },
    
    async syncFhirToOpenmrs() {
      await this.syncFhir({ source: 'fhir', target: 'openmrs' })
    },
    
    async restartAllContainers() {
      if (confirm('Are you sure you want to restart all containers?')) {
        // Implementation for restarting all containers
        console.log('Restarting all containers...')
      }
    }
  },
  
  async mounted() {
    await this.refreshAll()
    
    // Auto-refresh if enabled
    if (this.autoRefresh) {
      this.refreshInterval = setInterval(() => {
        this.refreshAll()
      }, 30000) // Refresh every 30 seconds
    }
  },
  
  beforeUnmount() {
    if (this.refreshInterval) {
      clearInterval(this.refreshInterval)
    }
  }
}
</script>

<style scoped>
.card {
  transition: transform 0.2s ease-in-out;
}

.card:hover {
  transform: translateY(-2px);
}

.list-group-item {
  border-left: 4px solid transparent;
}

.list-group-item:nth-child(odd) {
  background-color: #f8f9fa;
}

.btn {
  transition: all 0.2s ease-in-out;
}

.spinner-border {
  width: 3rem;
  height: 3rem;
}
</style>
