<template>
  <div class="card h-100">
    <div class="card-header d-flex justify-content-between align-items-center">
      <h6 class="mb-0">{{ network.name }}</h6>
      <span class="badge" :class="healthBadgeClass">
        {{ healthStatus }}
      </span>
    </div>
    <div class="card-body">
      <div class="row text-center">
        <div class="col-6">
          <div class="border-end">
            <h4 class="text-primary mb-1">{{ containers.length }}</h4>
            <small class="text-muted">Containers</small>
          </div>
        </div>
        <div class="col-6">
          <h4 class="text-success mb-1">{{ healthyContainers }}</h4>
          <small class="text-muted">Healthy</small>
        </div>
      </div>
      
      <div class="mt-3">
        <small class="text-muted d-block mb-2">Network: {{ network.subnet }}</small>
        <div class="d-flex justify-content-between">
          <button 
            class="btn btn-outline-primary btn-sm"
            @click="toggleExpanded"
          >
            <i class="bi" :class="expanded ? 'bi-chevron-up' : 'bi-chevron-down'"></i>
            {{ expanded ? 'Collapse' : 'Expand' }}
          </button>
          <button 
            class="btn btn-outline-secondary btn-sm"
            @click="$emit('refresh')"
          >
            <i class="bi bi-arrow-clockwise"></i>
          </button>
        </div>
      </div>
      
      <!-- Expanded Container List -->
      <div v-if="expanded" class="mt-3">
        <div class="border-top pt-3">
          <h6 class="mb-2">Containers:</h6>
          <div class="list-group list-group-flush">
            <div 
              v-for="container in containers" 
              :key="container.id"
              class="list-group-item px-0 py-2 d-flex justify-content-between align-items-center"
            >
              <div>
                <div class="fw-bold">{{ container.name }}</div>
                <small class="text-muted">{{ container.image }}</small>
              </div>
              <div class="d-flex align-items-center gap-2">
                <span class="badge" :class="getContainerHealthBadge(container.health)">
                  {{ container.health }}
                </span>
                <div class="btn-group btn-group-sm">
                  <button 
                    class="btn btn-outline-primary"
                    @click="restartContainer(container.id)"
                    :disabled="container.health === 'starting'"
                    title="Restart"
                  >
                    <i class="bi bi-arrow-clockwise"></i>
                  </button>
                  <button 
                    class="btn btn-outline-secondary"
                    @click="viewContainerDetails(container)"
                    title="Details"
                  >
                    <i class="bi bi-info-circle"></i>
                  </button>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
    
    <!-- Container Details Modal -->
    <div v-if="showModal" class="modal fade show d-block" style="background: rgba(0,0,0,0.5);" tabindex="-1">
      <div class="modal-dialog modal-lg">
        <div class="modal-content">
          <div class="modal-header">
            <h5 class="modal-title">Container Configuration - {{ selectedContainer?.name }}</h5>
            <button type="button" class="btn-close" @click="closeModal"></button>
          </div>
          <div class="modal-body" v-if="selectedContainer">
            <div class="row mb-3">
              <div class="col-md-6">
                <strong>Name:</strong> {{ selectedContainer.name }}
              </div>
              <div class="col-md-6">
                <strong>Image:</strong> {{ selectedContainer.image }}
              </div>
            </div>
            <div class="row mb-3">
              <div class="col-md-6">
                <strong>Status:</strong> 
                <span class="badge" :class="getContainerHealthBadge(selectedContainer.health)">
                  {{ selectedContainer.health }}
                </span>
              </div>
              <div class="col-md-6">
                <strong>Ports:</strong> {{ selectedContainer.ports || 'None' }}
              </div>
            </div>
            
            <h6 class="mt-4 mb-3">Environment Variables:</h6>
            <div class="table-responsive">
              <table class="table table-sm">
                <thead>
                  <tr>
                    <th>Variable</th>
                    <th>Value</th>
                    <th>Actions</th>
                  </tr>
                </thead>
                <tbody>
                  <tr v-for="envVar in selectedContainer.envVars" :key="envVar.key">
                    <td>
                      <code>{{ envVar.key }}</code>
                    </td>
                    <td>
                      <input 
                        v-if="envVar.editable"
                        v-model="envVar.value"
                        class="form-control form-control-sm"
                        type="text"
                      >
                      <span v-else class="text-muted">{{ envVar.value }}</span>
                    </td>
                    <td>
                      <span v-if="envVar.editable" class="badge bg-success">Editable</span>
                      <span v-else class="badge bg-secondary">Read-only</span>
                    </td>
                  </tr>
                </tbody>
              </table>
            </div>
          </div>
          <div class="modal-footer">
            <button type="button" class="btn btn-secondary" @click="closeModal">Close</button>
            <button 
              type="button" 
              class="btn btn-primary"
              @click="saveContainerConfig"
              v-if="selectedContainer"
            >
              Save Configuration
            </button>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
export default {
  name: 'NetworkCard',
  props: {
    network: {
      type: Object,
      required: true
    },
    containers: {
      type: Array,
      default: () => []
    },
    health: {
      type: String,
      default: 'unknown'
    }
  },
  
  data() {
    return {
      expanded: false,
      selectedContainer: null,
      showModal: false
    }
  },
  
  computed: {
    healthyContainers() {
      return this.containers.filter(c => c.health === 'healthy').length
    },
    
    healthStatus() {
      switch (this.health) {
        case 'healthy': return '🟢 Healthy'
        case 'warning': return '🟡 Warning'
        case 'unhealthy': return '🔴 Unhealthy'
        default: return '⚪ Unknown'
      }
    },
    
    healthBadgeClass() {
      switch (this.health) {
        case 'healthy': return 'bg-success'
        case 'warning': return 'bg-warning'
        case 'unhealthy': return 'bg-danger'
        default: return 'bg-secondary'
      }
    }
  },
  
  methods: {
    toggleExpanded() {
      this.expanded = !this.expanded
    },
    
    getContainerHealthBadge(health) {
      switch (health) {
        case 'healthy': return 'bg-success'
        case 'unhealthy': return 'bg-danger'
        case 'starting': return 'bg-warning'
        case 'stopped': return 'bg-secondary'
        default: return 'bg-light text-dark'
      }
    },
    
    async restartContainer(containerId) {
      try {
        await this.$store.dispatch('restartContainer', containerId)
        this.$toast.success(`Container ${containerId} restarted successfully`)
      } catch (error) {
        this.$toast.error(`Failed to restart container: ${error.message}`)
      }
    },
    
    viewContainerDetails(container) {
      this.selectedContainer = { ...container }
      this.showModal = true
    },
    
    closeModal() {
      this.showModal = false
      this.selectedContainer = null
    },
    
    async saveContainerConfig() {
      if (!this.selectedContainer) return
      
      try {
        await this.$store.dispatch('updateContainerConfig', {
          id: this.selectedContainer.id,
          envVars: this.selectedContainer.envVars
        })
        this.$toast.success('Container configuration updated successfully')
        this.closeModal()
      } catch (error) {
        this.$toast.error(`Failed to update configuration: ${error.message}`)
      }
    }
  }
}
</script>

<style scoped>
.card {
  transition: all 0.2s ease-in-out;
}

.card:hover {
  box-shadow: 0 4px 8px rgba(0,0,0,0.1);
}

.list-group-item {
  border: none;
  border-bottom: 1px solid #dee2e6;
}

.list-group-item:last-child {
  border-bottom: none;
}

.btn-group .btn {
  border-radius: 0.25rem;
}

.btn-group .btn:not(:last-child) {
  margin-right: 0.25rem;
}

.badge {
  font-size: 0.75rem;
}
</style>
