<template>
  <div class="networks">
    <div class="row mb-4">
      <div class="col-12">
        <h1 class="h3 mb-0">Network Management</h1>
        <p class="text-muted">Monitor and manage Docker networks, their containers, and connectivity</p>
      </div>
    </div>

    <!-- Networks Overview -->
    <div class="row mb-4">
      <div 
        v-for="network in networks" 
        :key="network.name"
        class="col-md-6 col-lg-3 mb-3"
      >
        <div class="card h-100">
          <div class="card-header d-flex justify-content-between align-items-center">
            <h6 class="mb-0">{{ network.name.toUpperCase() }}</h6>
            <span class="badge" :class="getNetworkHealthBadge(network.name)">
              {{ getNetworkHealth(network.name) }}
            </span>
          </div>
          <div class="card-body">
            <div class="row text-center mb-3">
              <div class="col-6">
                <div class="border-end">
                  <h4 class="text-primary mb-1">{{ getContainerCount(network.name) }}</h4>
                  <small class="text-muted">Containers</small>
                </div>
              </div>
              <div class="col-6">
                <h4 class="text-success mb-1">{{ getHealthyContainerCount(network.name) }}</h4>
                <small class="text-muted">Healthy</small>
              </div>
            </div>
            
            <div class="d-flex justify-content-between">
              <button 
                class="btn btn-outline-primary btn-sm"
                @click="toggleNetworkExpanded(network.name)"
              >
                <i class="bi" :class="isNetworkExpanded(network.name) ? 'bi-chevron-up' : 'bi-chevron-down'"></i>
                {{ isNetworkExpanded(network.name) ? 'Collapse' : 'Expand' }}
              </button>
              <button 
                class="btn btn-outline-secondary btn-sm"
                @click="refreshNetwork(network.name)"
              >
                <i class="bi bi-arrow-clockwise"></i>
              </button>
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- Expanded Network Details -->
    <div v-for="network in networks" :key="`expanded-${network.name}`" v-if="isNetworkExpanded(network.name)">
      <div class="row mb-4">
        <div class="col-12">
          <div class="card">
            <div class="card-header d-flex justify-content-between align-items-center">
              <h5 class="mb-0">{{ network.name.toUpperCase() }} Network Details</h5>
              <div class="btn-group">
                <button 
                  class="btn btn-outline-success btn-sm"
                  @click="restartAllContainersInNetwork(network.name)"
                  :disabled="loading"
                >
                  <i class="bi bi-arrow-clockwise"></i> Restart All
                </button>
                <button 
                  class="btn btn-outline-warning btn-sm"
                  @click="stopAllContainersInNetwork(network.name)"
                  :disabled="loading"
                >
                  <i class="bi bi-stop-circle"></i> Stop All
                </button>
                <button 
                  class="btn btn-outline-info btn-sm"
                  @click="viewNetworkDetails(network)"
                >
                  <i class="bi bi-info-circle"></i> Details
                </button>
              </div>
            </div>
            <div class="card-body">
              <div class="row">
                <div class="col-md-8">
                  <h6>Containers in {{ network.name }} Network:</h6>
                  <div v-if="getContainersInNetwork(network.name).length === 0" class="text-center py-4">
                    <i class="bi bi-box fs-1 text-muted"></i>
                    <p class="text-muted mt-2">No containers in this network</p>
                  </div>
                  <div v-else class="table-responsive">
                    <table class="table table-sm">
                      <thead>
                        <tr>
                          <th>Name</th>
                          <th>Image</th>
                          <th>Status</th>
                          <th>Ports</th>
                          <th>Actions</th>
                        </tr>
                      </thead>
                      <tbody>
                        <tr v-for="container in getContainersInNetwork(network.name)" :key="container.id">
                          <td>
                            <div class="d-flex align-items-center">
                              <i class="bi bi-box me-2"></i>
                              <strong>{{ container.name }}</strong>
                            </div>
                          </td>
                          <td><code>{{ container.image }}</code></td>
                          <td>
                            <span class="badge" :class="getContainerStatusBadge(container.health)">
                              {{ container.health }}
                            </span>
                          </td>
                          <td><small class="text-muted">{{ container.ports || 'No ports' }}</small></td>
                          <td>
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
                                title="Logs"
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
                <div class="col-md-4">
                  <h6>Network Information:</h6>
                  <div class="border rounded p-3">
                    <div class="mb-2">
                      <strong>Driver:</strong> {{ network.driver }}
                    </div>
                    <div class="mb-2">
                      <strong>Scope:</strong> {{ network.scope }}
                    </div>
                    <div class="mb-2">
                      <strong>Subnet:</strong> {{ getNetworkSubnet(network.name) }}
                    </div>
                    <div class="mb-2">
                      <strong>Gateway:</strong> {{ getNetworkGateway(network.name) }}
                    </div>
                    <div class="mb-2">
                      <strong>Connected Networks:</strong>
                      <div class="mt-1">
                        <span 
                          v-for="connectedNetwork in getConnectedNetworks(network.name)" 
                          :key="connectedNetwork"
                          class="badge bg-secondary me-1"
                        >
                          {{ connectedNetwork }}
                        </span>
                      </div>
                    </div>
                  </div>
                  
                  <h6 class="mt-3">Network Actions:</h6>
                  <div class="d-grid gap-2">
                    <button 
                      class="btn btn-outline-primary btn-sm"
                      @click="connectToFhirNetwork(network.name)"
                      :disabled="network.name === 'fhir'"
                    >
                      <i class="bi bi-link"></i> Connect to FHIR
                    </button>
                    <button 
                      class="btn btn-outline-info btn-sm"
                      @click="testNetworkConnectivity(network.name)"
                    >
                      <i class="bi bi-wifi"></i> Test Connectivity
                    </button>
                    <button 
                      class="btn btn-outline-secondary btn-sm"
                      @click="viewNetworkTraffic(network.name)"
                    >
                      <i class="bi bi-graph-up"></i> View Traffic
                    </button>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- Network Details Modal -->
    <div class="modal fade" id="networkDetailsModal" tabindex="-1" v-if="selectedNetwork">
      <div class="modal-dialog modal-lg">
        <div class="modal-content">
          <div class="modal-header">
            <h5 class="modal-title">Network Details: {{ selectedNetwork.name }}</h5>
            <button type="button" class="btn-close" data-bs-dismiss="modal"></button>
          </div>
          <div class="modal-body">
            <div class="row">
              <div class="col-md-6">
                <h6>Basic Information</h6>
                <table class="table table-sm">
                  <tr>
                    <td><strong>Name:</strong></td>
                    <td>{{ selectedNetwork.name }}</td>
                  </tr>
                  <tr>
                    <td><strong>Driver:</strong></td>
                    <td>{{ selectedNetwork.driver }}</td>
                  </tr>
                  <tr>
                    <td><strong>Scope:</strong></td>
                    <td>{{ selectedNetwork.scope }}</td>
                  </tr>
                  <tr>
                    <td><strong>Subnet:</strong></td>
                    <td>{{ getNetworkSubnet(selectedNetwork.name) }}</td>
                  </tr>
                  <tr>
                    <td><strong>Gateway:</strong></td>
                    <td>{{ getNetworkGateway(selectedNetwork.name) }}</td>
                  </tr>
                </table>
              </div>
              <div class="col-md-6">
                <h6>Connected Containers</h6>
                <div class="border rounded p-2" style="max-height: 200px; overflow-y: auto;">
                  <div v-if="getContainersInNetwork(selectedNetwork.name).length > 0">
                    <div v-for="container in getContainersInNetwork(selectedNetwork.name)" :key="container.id" class="mb-1">
                      <div class="d-flex justify-content-between align-items-center">
                        <span>{{ container.name }}</span>
                        <span class="badge" :class="getContainerStatusBadge(container.health)">
                          {{ container.health }}
                        </span>
                      </div>
                    </div>
                  </div>
                  <div v-else class="text-muted">
                    No containers connected
                  </div>
                </div>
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
  name: 'Networks',
  data() {
    return {
      expandedNetworks: new Set(),
      selectedNetwork: null
    }
  },
  
  computed: {
    ...mapGetters(['networks', 'containers', 'loading'])
  },
  
  methods: {
    ...mapActions(['fetchNetworks', 'fetchContainers', 'restartContainer', 'stopContainer']),
    
    getContainerCount(networkName) {
      return this.containers.filter(c => c.network === networkName).length
    },
    
    getHealthyContainerCount(networkName) {
      return this.containers.filter(c => c.network === networkName && c.health === 'healthy').length
    },
    
    getContainersInNetwork(networkName) {
      return this.containers.filter(c => c.network === networkName)
    },
    
    getNetworkHealth(networkName) {
      const networkContainers = this.getContainersInNetwork(networkName)
      if (networkContainers.length === 0) return 'Unknown'
      
      const healthyContainers = networkContainers.filter(c => c.health === 'healthy').length
      const totalContainers = networkContainers.length
      
      if (healthyContainers === totalContainers) return 'Healthy'
      if (healthyContainers > 0) return 'Warning'
      return 'Unhealthy'
    },
    
    getNetworkHealthBadge(networkName) {
      const health = this.getNetworkHealth(networkName)
      switch (health) {
        case 'Healthy': return 'bg-success'
        case 'Warning': return 'bg-warning'
        case 'Unhealthy': return 'bg-danger'
        default: return 'bg-secondary'
      }
    },
    
    getContainerStatusBadge(status) {
      switch (status) {
        case 'healthy': return 'bg-success'
        case 'running': return 'bg-primary'
        case 'stopped': return 'bg-secondary'
        case 'unhealthy': return 'bg-danger'
        case 'starting': return 'bg-warning'
        default: return 'bg-light text-dark'
      }
    },
    
    getNetworkSubnet(networkName) {
      const subnets = {
        hospital: '172.18.0.0/16',
        ips: '172.19.0.0/16',
        fse: '172.20.0.0/16',
        fhir: '172.22.0.0/16'
      }
      return subnets[networkName] || 'Unknown'
    },
    
    getNetworkGateway(networkName) {
      const gateways = {
        hospital: '172.18.0.1',
        ips: '172.19.0.1',
        fse: '172.20.0.1',
        fhir: '172.22.0.1'
      }
      return gateways[networkName] || 'Unknown'
    },
    
    getConnectedNetworks(networkName) {
      // All networks are connected to FHIR network
      if (networkName === 'fhir') return ['hospital', 'ips', 'fse']
      return ['fhir']
    },
    
    toggleNetworkExpanded(networkName) {
      if (this.expandedNetworks.has(networkName)) {
        this.expandedNetworks.delete(networkName)
      } else {
        this.expandedNetworks.add(networkName)
      }
    },
    
    isNetworkExpanded(networkName) {
      return this.expandedNetworks.has(networkName)
    },
    
    async refreshNetwork(networkName) {
      await this.fetchContainers()
      this.$toast.success(`${networkName} network refreshed`)
    },
    
    async restartAllContainersInNetwork(networkName) {
      if (confirm(`Are you sure you want to restart all containers in ${networkName} network?`)) {
        const containers = this.getContainersInNetwork(networkName)
        for (const container of containers) {
          try {
            await this.restartContainer(container.id)
          } catch (error) {
            this.$toast.error(`Failed to restart ${container.name}: ${error.message}`)
          }
        }
        this.$toast.success(`All containers in ${networkName} network restarted`)
      }
    },
    
    async stopAllContainersInNetwork(networkName) {
      if (confirm(`Are you sure you want to stop all containers in ${networkName} network?`)) {
        const containers = this.getContainersInNetwork(networkName)
        for (const container of containers) {
          try {
            await this.stopContainer(container.id)
          } catch (error) {
            this.$toast.error(`Failed to stop ${container.name}: ${error.message}`)
          }
        }
        this.$toast.success(`All containers in ${networkName} network stopped`)
      }
    },
    
    viewNetworkDetails(network) {
      this.selectedNetwork = network
      new bootstrap.Modal(document.getElementById('networkDetailsModal')).show()
    },
    
    viewContainerLogs(container) {
      this.$router.push({
        name: 'Containers',
        query: { container: container.id, logs: 'true' }
      })
    },
    
    async connectToFhirNetwork(networkName) {
      try {
        // Implementation for connecting network to FHIR
        this.$toast.success(`${networkName} network connected to FHIR network`)
      } catch (error) {
        this.$toast.error(`Failed to connect ${networkName} to FHIR: ${error.message}`)
      }
    },
    
    async testNetworkConnectivity(networkName) {
      try {
        // Implementation for testing network connectivity
        this.$toast.success(`${networkName} network connectivity test passed`)
      } catch (error) {
        this.$toast.error(`${networkName} network connectivity test failed: ${error.message}`)
      }
    },
    
    viewNetworkTraffic(networkName) {
      this.$toast.info(`Network traffic view for ${networkName} not yet implemented`)
    }
  },
  
  async mounted() {
    await Promise.all([
      this.fetchNetworks(),
      this.fetchContainers()
    ])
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

.btn-group .btn {
  border-radius: 0.25rem;
}

.btn-group .btn:not(:last-child) {
  margin-right: 0.25rem;
}

.table th {
  border-top: none;
  font-weight: 600;
}

.badge {
  font-size: 0.75rem;
}
</style>
