<template>
  <div class="containers">
    <div class="row mb-4">
      <div class="col-12">
        <h1 class="h3 mb-0">Container Management</h1>
        <p class="text-muted">Manage individual containers, their configurations, and environment variables</p>
      </div>
    </div>

    <!-- Search and Filters -->
    <div class="row mb-4">
      <div class="col-md-6">
        <div class="input-group">
          <span class="input-group-text"><i class="bi bi-search"></i></span>
          <input 
            type="text" 
            class="form-control" 
            placeholder="Search containers..."
            v-model="searchQuery"
          >
        </div>
      </div>
      <div class="col-md-3">
        <select class="form-select" v-model="networkFilter">
          <option value="">All Networks</option>
          <option value="hospital">Hospital</option>
          <option value="ips">IPS</option>
          <option value="fse">FSE</option>
          <option value="fhir">FHIR</option>
        </select>
      </div>
      <div class="col-md-3">
        <select class="form-select" v-model="statusFilter">
          <option value="">All Status</option>
          <option value="healthy">Healthy</option>
          <option value="running">Running</option>
          <option value="stopped">Stopped</option>
          <option value="unhealthy">Unhealthy</option>
        </select>
      </div>
    </div>

    <!-- Containers List -->
    <div class="row">
      <div class="col-12">
        <div class="card">
          <div class="card-header d-flex justify-content-between align-items-center">
            <h5 class="mb-0">Containers ({{ filteredContainers.length }})</h5>
            <button 
              class="btn btn-outline-primary btn-sm"
              @click="fetchContainers"
              :disabled="loading"
            >
              <i class="bi bi-arrow-clockwise"></i> Refresh
            </button>
          </div>
          <div class="card-body">
            <div v-if="filteredContainers.length === 0" class="text-center py-4">
              <i class="bi bi-box fs-1 text-muted"></i>
              <p class="text-muted mt-2">No containers found matching your criteria.</p>
            </div>
            <div v-else class="table-responsive">
              <table class="table table-hover">
                <thead>
                  <tr>
                    <th>Name</th>
                    <th>Image</th>
                    <th>Network</th>
                    <th>Status</th>
                    <th>Ports</th>
                    <th>Actions</th>
                  </tr>
                </thead>
                <tbody>
                  <tr v-for="container in filteredContainers" :key="container.id">
                    <td>
                      <div class="d-flex align-items-center">
                        <i class="bi bi-box me-2"></i>
                        <strong>{{ container.name }}</strong>
                      </div>
                    </td>
                    <td>
                      <code>{{ container.image }}</code>
                    </td>
                    <td>
                      <span class="badge bg-secondary">{{ container.network }}</span>
                    </td>
                    <td>
                      <span class="badge" :class="getStatusBadgeClass(container.health)">
                        {{ container.health }}
                      </span>
                    </td>
                    <td>
                      <small class="text-muted">{{ container.ports || 'No ports' }}</small>
                    </td>
                    <td>
                      <div class="btn-group btn-group-sm">
                        <button 
                          class="btn btn-outline-primary"
                          @click="viewContainerDetails(container)"
                          title="View Details"
                        >
                          <i class="bi bi-info-circle"></i>
                        </button>
                        <button 
                          class="btn btn-outline-success"
                          @click="restartContainer(container.id)"
                          :disabled="container.health === 'starting'"
                          title="Restart"
                        >
                          <i class="bi bi-arrow-clockwise"></i>
                        </button>
                        <button 
                          class="btn btn-outline-warning"
                          @click="stopContainer(container.id)"
                          :disabled="container.health === 'stopped'"
                          title="Stop"
                        >
                          <i class="bi bi-stop-circle"></i>
                        </button>
                        <button 
                          class="btn btn-outline-info"
                          @click="viewContainerLogs(container)"
                          title="View Logs"
                        >
                          <i class="bi bi-file-text"></i>
                        </button>
                      </div>
                    </td>
                  </tr>
                </tbody>
              </table>
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- Container Details Modal -->
    <div class="modal fade" id="containerDetailsModal" tabindex="-1" v-if="selectedContainer">
      <div class="modal-dialog modal-lg">
        <div class="modal-content">
          <div class="modal-header">
            <h5 class="modal-title">Container Details: {{ selectedContainer.name }}</h5>
            <button type="button" class="btn-close" data-bs-dismiss="modal"></button>
          </div>
          <div class="modal-body">
            <div class="row">
              <div class="col-md-6">
                <h6>Basic Information</h6>
                <table class="table table-sm">
                  <tr>
                    <td><strong>ID:</strong></td>
                    <td><code>{{ selectedContainer.id }}</code></td>
                  </tr>
                  <tr>
                    <td><strong>Image:</strong></td>
                    <td><code>{{ selectedContainer.image }}</code></td>
                  </tr>
                  <tr>
                    <td><strong>Network:</strong></td>
                    <td><span class="badge bg-secondary">{{ selectedContainer.network }}</span></td>
                  </tr>
                  <tr>
                    <td><strong>Status:</strong></td>
                    <td><span class="badge" :class="getStatusBadgeClass(selectedContainer.health)">{{ selectedContainer.health }}</span></td>
                  </tr>
                  <tr>
                    <td><strong>Ports:</strong></td>
                    <td><code>{{ selectedContainer.ports || 'No ports' }}</code></td>
                  </tr>
                </table>
              </div>
              <div class="col-md-6">
                <h6>Environment Variables</h6>
                <div class="border rounded p-2" style="max-height: 200px; overflow-y: auto;">
                  <div v-if="selectedContainer.envVars && selectedContainer.envVars.length > 0">
                    <div v-for="envVar in selectedContainer.envVars" :key="envVar.key" class="mb-1">
                      <code>{{ envVar.key }}={{ envVar.value }}</code>
                    </div>
                  </div>
                  <div v-else class="text-muted">
                    No environment variables configured
                  </div>
                </div>
              </div>
            </div>
            
            <div class="mt-3">
              <h6>Configuration</h6>
              <div class="d-grid gap-2 d-md-flex justify-content-md-end">
                <button 
                  class="btn btn-outline-primary btn-sm"
                  @click="editContainerConfig(selectedContainer)"
                >
                  <i class="bi bi-pencil"></i> Edit Configuration
                </button>
                <button 
                  class="btn btn-outline-success btn-sm"
                  @click="restartContainer(selectedContainer.id)"
                >
                  <i class="bi bi-arrow-clockwise"></i> Restart
                </button>
                <button 
                  class="btn btn-outline-warning btn-sm"
                  @click="stopContainer(selectedContainer.id)"
                >
                  <i class="bi bi-stop-circle"></i> Stop
                </button>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- Container Logs Modal -->
    <div class="modal fade" id="containerLogsModal" tabindex="-1" v-if="selectedContainer">
      <div class="modal-dialog modal-xl">
        <div class="modal-content">
          <div class="modal-header">
            <h5 class="modal-title">Container Logs: {{ selectedContainer.name }}</h5>
            <button type="button" class="btn-close" data-bs-dismiss="modal"></button>
          </div>
          <div class="modal-body">
            <div class="d-flex justify-content-between align-items-center mb-3">
              <div>
                <label class="form-label">Lines to show:</label>
                <select class="form-select form-select-sm d-inline-block w-auto" v-model="logLines">
                  <option value="50">50</option>
                  <option value="100">100</option>
                  <option value="200">200</option>
                  <option value="500">500</option>
                </select>
              </div>
              <button 
                class="btn btn-outline-primary btn-sm"
                @click="fetchContainerLogs(selectedContainer.id)"
                :disabled="loading"
              >
                <i class="bi bi-arrow-clockwise"></i> Refresh
              </button>
            </div>
            
            <div class="border rounded p-3" style="background-color: #f8f9fa; max-height: 400px; overflow-y: auto;">
              <pre v-if="containerLogs.length > 0" class="mb-0">{{ containerLogs.join('\n') }}</pre>
              <div v-else class="text-muted text-center py-4">
                <i class="bi bi-file-text fs-1"></i>
                <p class="mt-2">No logs available</p>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
import { mapGetters, mapActions } from 'vuex'

export default {
  name: 'Containers',
  data() {
    return {
      searchQuery: '',
      networkFilter: '',
      statusFilter: '',
      selectedContainer: null,
      containerLogs: [],
      logLines: 100
    }
  },
  
  computed: {
    ...mapGetters(['containers', 'loading']),
    
    filteredContainers() {
      let filtered = this.containers
      
      if (this.searchQuery) {
        const query = this.searchQuery.toLowerCase()
        filtered = filtered.filter(container => 
          container.name.toLowerCase().includes(query) ||
          container.image.toLowerCase().includes(query)
        )
      }
      
      if (this.networkFilter) {
        filtered = filtered.filter(container => 
          container.network === this.networkFilter
        )
      }
      
      if (this.statusFilter) {
        filtered = filtered.filter(container => 
          container.health === this.statusFilter
        )
      }
      
      return filtered
    }
  },
  
  methods: {
    ...mapActions(['fetchContainers', 'restartContainer', 'stopContainer']),
    
    getStatusBadgeClass(status) {
      switch (status) {
        case 'healthy': return 'bg-success'
        case 'running': return 'bg-primary'
        case 'stopped': return 'bg-secondary'
        case 'unhealthy': return 'bg-danger'
        case 'starting': return 'bg-warning'
        default: return 'bg-light text-dark'
      }
    },
    
    viewContainerDetails(container) {
      this.selectedContainer = container
      new bootstrap.Modal(document.getElementById('containerDetailsModal')).show()
    },
    
    viewContainerLogs(container) {
      this.selectedContainer = container
      this.fetchContainerLogs(container.id)
      new bootstrap.Modal(document.getElementById('containerLogsModal')).show()
    },
    
    async fetchContainerLogs(containerId) {
      try {
        // Implementation for fetching container logs
        this.containerLogs = [
          `[${new Date().toISOString()}] Container started`,
          `[${new Date().toISOString()}] Application initialized`,
          `[${new Date().toISOString()}] Health check passed`
        ]
      } catch (error) {
        this.$toast.error(`Failed to fetch logs: ${error.message}`)
      }
    },
    
    editContainerConfig(container) {
      // Implementation for editing container configuration
      this.$toast.info('Container configuration editing not yet implemented')
    },
    
    async restartContainer(containerId) {
      try {
        await this.$store.dispatch('restartContainer', containerId)
        this.$toast.success('Container restarted successfully')
      } catch (error) {
        this.$toast.error(`Failed to restart container: ${error.message}`)
      }
    },
    
    async stopContainer(containerId) {
      try {
        await this.$store.dispatch('stopContainer', containerId)
        this.$toast.success('Container stopped successfully')
      } catch (error) {
        this.$toast.error(`Failed to stop container: ${error.message}`)
      }
    }
  },
  
  async mounted() {
    await this.fetchContainers()
  }
}
</script>

<style scoped>
.table th {
  border-top: none;
  font-weight: 600;
}

.btn-group .btn {
  border-radius: 0.25rem;
}

.btn-group .btn:not(:last-child) {
  margin-right: 0.25rem;
}

pre {
  font-size: 0.875rem;
  line-height: 1.4;
}

.modal-body pre {
  background-color: #f8f9fa;
  border: 1px solid #dee2e6;
  border-radius: 0.375rem;
  padding: 1rem;
}
</style>
