import { createStore } from 'vuex'
import dockerService from '@/services/dockerService'
import fhirService from '@/services/fhirService'

export default createStore({
  state: {
    networks: [],
    containers: [],
    fhirEndpoints: [],
    logs: [],
    globalHealth: 'unknown',
    lastFhirSync: null,
    autoRefresh: true,
    loading: false,
    error: null
  },
  
  getters: {
    networks: state => state.networks,
    containers: state => state.containers,
    fhirEndpoints: state => state.fhirEndpoints,
    logs: state => state.logs,
    globalHealth: state => state.globalHealth,
    lastFhirSync: state => state.lastFhirSync,
    autoRefresh: state => state.autoRefresh,
    loading: state => state.loading,
    error: state => state.error,
    
    containersByNetwork: state => {
      const grouped = {}
      state.containers.forEach(container => {
        if (!grouped[container.network]) {
          grouped[container.network] = []
        }
        grouped[container.network].push(container)
      })
      return grouped
    },
    
    networkHealth: state => {
      const health = {}
      state.networks.forEach(network => {
        const networkContainers = state.containers.filter(c => c.network === network.name)
        const healthyContainers = networkContainers.filter(c => c.health === 'healthy').length
        const totalContainers = networkContainers.length
        
        if (totalContainers === 0) {
          health[network.name] = 'unknown'
        } else if (healthyContainers === totalContainers) {
          health[network.name] = 'healthy'
        } else if (healthyContainers > 0) {
          health[network.name] = 'warning'
        } else {
          health[network.name] = 'unhealthy'
        }
      })
      return health
    }
  },
  
  mutations: {
    SET_NETWORKS(state, networks) {
      state.networks = networks
    },
    
    SET_CONTAINERS(state, containers) {
      state.containers = containers
    },
    
    SET_FHIR_ENDPOINTS(state, endpoints) {
      state.fhirEndpoints = endpoints
    },
    
    ADD_LOG(state, log) {
      state.logs.unshift({
        id: Date.now(),
        timestamp: new Date().toISOString(),
        ...log
      })
      // Keep only last 100 logs
      if (state.logs.length > 100) {
        state.logs = state.logs.slice(0, 100)
      }
    },
    
    SET_GLOBAL_HEALTH(state, health) {
      state.globalHealth = health
    },
    
    SET_LAST_FHIR_SYNC(state, timestamp) {
      state.lastFhirSync = timestamp
    },
    
    SET_AUTO_REFRESH(state, enabled) {
      state.autoRefresh = enabled
    },
    
    SET_LOADING(state, loading) {
      state.loading = loading
    },
    
    SET_ERROR(state, error) {
      state.error = error
    },
    
    UPDATE_CONTAINER(state, updatedContainer) {
      const index = state.containers.findIndex(c => c.id === updatedContainer.id)
      if (index !== -1) {
        state.containers.splice(index, 1, updatedContainer)
      }
    }
  },
  
  actions: {
    async fetchNetworks({ commit }) {
      try {
        commit('SET_LOADING', true)
        const networks = await dockerService.getNetworks()
        commit('SET_NETWORKS', networks)
        commit('SET_ERROR', null)
      } catch (error) {
        commit('SET_ERROR', error.message)
        commit('ADD_LOG', {
          type: 'error',
          action: 'fetch_networks',
          message: `Failed to fetch networks: ${error.message}`
        })
      } finally {
        commit('SET_LOADING', false)
      }
    },
    
    async fetchContainers({ commit }) {
      try {
        commit('SET_LOADING', true)
        const containers = await dockerService.getContainers()
        commit('SET_CONTAINERS', containers)
        commit('SET_ERROR', null)
      } catch (error) {
        commit('SET_ERROR', error.message)
        commit('ADD_LOG', {
          type: 'error',
          action: 'fetch_containers',
          message: `Failed to fetch containers: ${error.message}`
        })
      } finally {
        commit('SET_LOADING', false)
      }
    },
    
    async fetchFhirEndpoints({ commit }) {
      try {
        const endpoints = await fhirService.scanEndpoints()
        commit('SET_FHIR_ENDPOINTS', endpoints)
        commit('ADD_LOG', {
          type: 'info',
          action: 'scan_fhir_endpoints',
          message: `Found ${endpoints.length} FHIR endpoints`
        })
      } catch (error) {
        commit('SET_ERROR', error.message)
        commit('ADD_LOG', {
          type: 'error',
          action: 'scan_fhir_endpoints',
          message: `Failed to scan FHIR endpoints: ${error.message}`
        })
      }
    },
    
    async restartContainer({ commit }, containerId) {
      try {
        await dockerService.restartContainer(containerId)
        commit('ADD_LOG', {
          type: 'success',
          action: 'restart_container',
          message: `Container ${containerId} restarted successfully`
        })
        // Refresh containers
        await this.dispatch('fetchContainers')
      } catch (error) {
        commit('SET_ERROR', error.message)
        commit('ADD_LOG', {
          type: 'error',
          action: 'restart_container',
          message: `Failed to restart container ${containerId}: ${error.message}`
        })
      }
    },
    
    async stopContainer({ commit }, containerId) {
      try {
        await dockerService.stopContainer(containerId)
        commit('ADD_LOG', {
          type: 'warning',
          action: 'stop_container',
          message: `Container ${containerId} stopped`
        })
        // Refresh containers
        await this.dispatch('fetchContainers')
      } catch (error) {
        commit('SET_ERROR', error.message)
        commit('ADD_LOG', {
          type: 'error',
          action: 'stop_container',
          message: `Failed to stop container ${containerId}: ${error.message}`
        })
      }
    },
    
    async updateContainerConfig({ commit }, { id, envVars }) {
      try {
        await dockerService.updateContainerConfig(id, envVars)
        commit('ADD_LOG', {
          type: 'success',
          action: 'update_container_config',
          message: `Container ${id} configuration updated`
        })
        // Refresh containers
        await this.dispatch('fetchContainers')
      } catch (error) {
        commit('SET_ERROR', error.message)
        commit('ADD_LOG', {
          type: 'error',
          action: 'update_container_config',
          message: `Failed to update container ${id} configuration: ${error.message}`
        })
        throw error
      }
    },
    
    async syncFhir({ commit }, { source, target }) {
      try {
        const result = await fhirService.syncData(source, target)
        commit('SET_LAST_FHIR_SYNC', new Date().toISOString())
        commit('ADD_LOG', {
          type: 'success',
          action: 'fhir_sync',
          message: `FHIR sync completed: ${source} → ${target}`,
          details: result
        })
      } catch (error) {
        commit('SET_ERROR', error.message)
        commit('ADD_LOG', {
          type: 'error',
          action: 'fhir_sync',
          message: `FHIR sync failed: ${error.message}`
        })
      }
    },
    
    async fetchGlobalHealth({ commit, getters }) {
      const networkHealth = getters.networkHealth
      const healthValues = Object.values(networkHealth)
      
      if (healthValues.includes('unhealthy')) {
        commit('SET_GLOBAL_HEALTH', 'unhealthy')
      } else if (healthValues.includes('warning')) {
        commit('SET_GLOBAL_HEALTH', 'warning')
      } else if (healthValues.every(h => h === 'healthy')) {
        commit('SET_GLOBAL_HEALTH', 'healthy')
      } else {
        commit('SET_GLOBAL_HEALTH', 'unknown')
      }
    },
    
    async fetchLastFhirSync({ commit }) {
      try {
        const timestamp = await fhirService.getLastSyncTime()
        commit('SET_LAST_FHIR_SYNC', timestamp)
      } catch (error) {
        // Ignore error for last sync time
      }
    },
    
    toggleAutoRefresh({ commit, state }) {
      commit('SET_AUTO_REFRESH', !state.autoRefresh)
    },
    
    clearLogs({ commit }) {
      commit('SET_LOGS', [])
    }
  }
})
