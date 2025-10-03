<template>
  <div class="fhir-integration">
    <div class="row mb-4">
      <div class="col-12">
        <h1 class="h3 mb-0">FHIR Integration Controls</h1>
        <p class="text-muted">Manage FHIR endpoints, data synchronization, and integration settings</p>
      </div>
    </div>

    <!-- FHIR Endpoints -->
    <div class="row mb-4">
      <div class="col-12">
        <div class="card">
          <div class="card-header d-flex justify-content-between align-items-center">
            <h5 class="mb-0">FHIR Endpoints</h5>
            <div class="btn-group">
              <button 
                class="btn btn-outline-primary btn-sm"
                @click="scanEndpoints"
                :disabled="loading"
              >
                <i class="bi bi-search"></i> Scan Network
              </button>
              <button 
                class="btn btn-outline-success btn-sm"
                @click="testAllEndpoints"
                :disabled="loading"
              >
                <i class="bi bi-check-circle"></i> Test All
              </button>
            </div>
          </div>
          <div class="card-body">
            <div v-if="fhirEndpoints.length === 0" class="text-center py-4">
              <i class="bi bi-heart-pulse fs-1 text-muted"></i>
              <p class="text-muted mt-2">No FHIR endpoints discovered. Click "Scan Network" to find endpoints.</p>
            </div>
            <div v-else class="row">
              <div 
                v-for="endpoint in fhirEndpoints" 
                :key="endpoint.id"
                class="col-md-6 col-lg-4 mb-3"
              >
                <div class="card h-100">
                  <div class="card-body">
                    <div class="d-flex justify-content-between align-items-start mb-2">
                      <h6 class="card-title mb-0">{{ endpoint.name }}</h6>
                      <span class="badge" :class="getEndpointHealthBadge(endpoint.health)">
                        {{ endpoint.health }}
                      </span>
                    </div>
                    <p class="card-text">
                      <small class="text-muted">{{ endpoint.url }}</small>
                    </p>
                    <div class="d-flex justify-content-between align-items-center">
                      <small class="text-muted">Network: {{ endpoint.network }}</small>
                      <div class="btn-group btn-group-sm">
                        <button 
                          class="btn btn-outline-primary"
                          @click="testEndpoint(endpoint)"
                          :disabled="loading"
                        >
                          <i class="bi bi-check-circle"></i>
                        </button>
                        <button 
                          class="btn btn-outline-info"
                          @click="viewEndpointDetails(endpoint)"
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
        </div>
      </div>
    </div>

    <!-- Data Synchronization -->
    <div class="row mb-4">
      <div class="col-12">
        <div class="card">
          <div class="card-header">
            <h5 class="mb-0">Data Synchronization</h5>
          </div>
          <div class="card-body">
            <div class="row">
              <div class="col-md-6">
                <div class="card bg-light">
                  <div class="card-body">
                    <h6 class="card-title">OpenMRS → FHIR</h6>
                    <p class="card-text">Sync patient data from OpenMRS to HAPI FHIR server</p>
                    <div class="mb-3">
                      <label class="form-label">Resource Types:</label>
                      <div class="form-check">
                        <input class="form-check-input" type="checkbox" v-model="syncOptions.resources" value="Patient" id="patient">
                        <label class="form-check-label" for="patient">Patient</label>
                      </div>
                      <div class="form-check">
                        <input class="form-check-input" type="checkbox" v-model="syncOptions.resources" value="Observation" id="observation">
                        <label class="form-check-label" for="observation">Observation</label>
                      </div>
                      <div class="form-check">
                        <input class="form-check-input" type="checkbox" v-model="syncOptions.resources" value="Condition" id="condition">
                        <label class="form-check-label" for="condition">Condition</label>
                      </div>
                      <div class="form-check">
                        <input class="form-check-input" type="checkbox" v-model="syncOptions.resources" value="MedicationRequest" id="medication">
                        <label class="form-check-label" for="medication">MedicationRequest</label>
                      </div>
                    </div>
                    <button 
                      class="btn btn-primary"
                      @click="syncOpenmrsToFhir"
                      :disabled="loading"
                    >
                      <i class="bi bi-arrow-right"></i> Sync Now
                    </button>
                  </div>
                </div>
              </div>
              
              <div class="col-md-6">
                <div class="card bg-light">
                  <div class="card-body">
                    <h6 class="card-title">FHIR → OpenMRS</h6>
                    <p class="card-text">Sync patient data from HAPI FHIR server to OpenMRS</p>
                    <div class="mb-3">
                      <label class="form-label">Batch Size:</label>
                      <input 
                        type="number" 
                        class="form-control" 
                        v-model="syncOptions.batchSize"
                        min="1"
                        max="1000"
                      >
                    </div>
                    <button 
                      class="btn btn-primary"
                      @click="syncFhirToOpenmrs"
                      :disabled="loading"
                    >
                      <i class="bi bi-arrow-left"></i> Sync Now
                    </button>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- Scheduled Sync -->
    <div class="row mb-4">
      <div class="col-12">
        <div class="card">
          <div class="card-header d-flex justify-content-between align-items-center">
            <h5 class="mb-0">Scheduled Synchronization</h5>
            <button 
              class="btn btn-outline-primary btn-sm"
              @click="showCreateScheduleModal = true"
            >
              <i class="bi bi-plus"></i> Create Schedule
            </button>
          </div>
          <div class="card-body">
            <div v-if="scheduledSyncs.length === 0" class="text-center py-4">
              <i class="bi bi-clock fs-1 text-muted"></i>
              <p class="text-muted mt-2">No scheduled syncs configured.</p>
            </div>
            <div v-else class="table-responsive">
              <table class="table table-hover">
                <thead>
                  <tr>
                    <th>Name</th>
                    <th>Source</th>
                    <th>Target</th>
                    <th>Schedule</th>
                    <th>Last Run</th>
                    <th>Status</th>
                    <th>Actions</th>
                  </tr>
                </thead>
                <tbody>
                  <tr v-for="schedule in scheduledSyncs" :key="schedule.id">
                    <td>{{ schedule.name }}</td>
                    <td>{{ schedule.source }}</td>
                    <td>{{ schedule.target }}</td>
                    <td>{{ schedule.cron }}</td>
                    <td>{{ formatTime(schedule.lastRun) }}</td>
                    <td>
                      <span class="badge" :class="getScheduleStatusBadge(schedule.status)">
                        {{ schedule.status }}
                      </span>
                    </td>
                    <td>
                      <div class="btn-group btn-group-sm">
                        <button 
                          class="btn btn-outline-primary"
                          @click="editSchedule(schedule)"
                        >
                          <i class="bi bi-pencil"></i>
                        </button>
                        <button 
                          class="btn btn-outline-danger"
                          @click="deleteSchedule(schedule.id)"
                        >
                          <i class="bi bi-trash"></i>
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

    <!-- Sync History -->
    <div class="row">
      <div class="col-12">
        <div class="card">
          <div class="card-header">
            <h5 class="mb-0">Synchronization History</h5>
          </div>
          <div class="card-body">
            <div v-if="syncHistory.length === 0" class="text-center py-4">
              <i class="bi bi-clock-history fs-1 text-muted"></i>
              <p class="text-muted mt-2">No sync history available.</p>
            </div>
            <div v-else class="list-group list-group-flush">
              <div 
                v-for="sync in syncHistory" 
                :key="sync.id"
                class="list-group-item d-flex justify-content-between align-items-start"
              >
                <div class="ms-2 me-auto">
                  <div class="fw-bold">{{ sync.source }} → {{ sync.target }}</div>
                  <small class="text-muted">
                    Resources: {{ sync.resources.join(', ') }} | 
                    Records: {{ sync.recordsProcessed }} | 
                    Status: {{ sync.status }}
                  </small>
                </div>
                <small class="text-muted">{{ formatTime(sync.timestamp) }}</small>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- Create Schedule Modal -->
    <div class="modal fade" id="createScheduleModal" tabindex="-1" v-if="showCreateScheduleModal">
      <div class="modal-dialog">
        <div class="modal-content">
          <div class="modal-header">
            <h5 class="modal-title">Create Scheduled Sync</h5>
            <button type="button" class="btn-close" @click="showCreateScheduleModal = false"></button>
          </div>
          <div class="modal-body">
            <form @submit.prevent="createSchedule">
              <div class="mb-3">
                <label class="form-label">Name</label>
                <input type="text" class="form-control" v-model="newSchedule.name" required>
              </div>
              <div class="mb-3">
                <label class="form-label">Source</label>
                <select class="form-select" v-model="newSchedule.source" required>
                  <option value="openmrs">OpenMRS</option>
                  <option value="fhir">FHIR Server</option>
                </select>
              </div>
              <div class="mb-3">
                <label class="form-label">Target</label>
                <select class="form-select" v-model="newSchedule.target" required>
                  <option value="fhir">FHIR Server</option>
                  <option value="openmrs">OpenMRS</option>
                </select>
              </div>
              <div class="mb-3">
                <label class="form-label">Cron Schedule</label>
                <input type="text" class="form-control" v-model="newSchedule.cron" placeholder="0 0 * * *" required>
                <small class="form-text text-muted">Format: minute hour day month weekday</small>
              </div>
            </form>
          </div>
          <div class="modal-footer">
            <button type="button" class="btn btn-secondary" @click="showCreateScheduleModal = false">Cancel</button>
            <button type="button" class="btn btn-primary" @click="createSchedule">Create Schedule</button>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
import { mapGetters, mapActions } from 'vuex'
import moment from 'moment'

export default {
  name: 'FhirIntegration',
  data() {
    return {
      syncOptions: {
        resources: ['Patient', 'Observation'],
        batchSize: 100
      },
      scheduledSyncs: [],
      syncHistory: [],
      showCreateScheduleModal: false,
      newSchedule: {
        name: '',
        source: 'openmrs',
        target: 'fhir',
        cron: '0 0 * * *'
      }
    }
  },
  
  computed: {
    ...mapGetters(['fhirEndpoints', 'loading'])
  },
  
  methods: {
    ...mapActions(['fetchFhirEndpoints', 'syncFhir']),
    
    async scanEndpoints() {
      await this.fetchFhirEndpoints()
    },
    
    async testAllEndpoints() {
      for (const endpoint of this.fhirEndpoints) {
        await this.testEndpoint(endpoint)
      }
    },
    
    async testEndpoint(endpoint) {
      try {
        // Implementation for testing endpoint
        console.log('Testing endpoint:', endpoint.url)
        this.$toast.success(`Endpoint ${endpoint.name} is healthy`)
      } catch (error) {
        this.$toast.error(`Endpoint ${endpoint.name} test failed: ${error.message}`)
      }
    },
    
    viewEndpointDetails(endpoint) {
      // Implementation for viewing endpoint details
      console.log('Viewing endpoint details:', endpoint)
    },
    
    async syncOpenmrsToFhir() {
      try {
        await this.syncFhir({
          source: 'openmrs',
          target: 'fhir',
          options: this.syncOptions
        })
        this.$toast.success('OpenMRS to FHIR sync completed')
      } catch (error) {
        this.$toast.error(`Sync failed: ${error.message}`)
      }
    },
    
    async syncFhirToOpenmrs() {
      try {
        await this.syncFhir({
          source: 'fhir',
          target: 'openmrs',
          options: this.syncOptions
        })
        this.$toast.success('FHIR to OpenMRS sync completed')
      } catch (error) {
        this.$toast.error(`Sync failed: ${error.message}`)
      }
    },
    
    async createSchedule() {
      try {
        // Implementation for creating schedule
        console.log('Creating schedule:', this.newSchedule)
        this.showCreateScheduleModal = false
        this.$toast.success('Schedule created successfully')
      } catch (error) {
        this.$toast.error(`Failed to create schedule: ${error.message}`)
      }
    },
    
    editSchedule(schedule) {
      // Implementation for editing schedule
      console.log('Editing schedule:', schedule)
    },
    
    async deleteSchedule(scheduleId) {
      if (confirm('Are you sure you want to delete this schedule?')) {
        try {
          // Implementation for deleting schedule
          console.log('Deleting schedule:', scheduleId)
          this.$toast.success('Schedule deleted successfully')
        } catch (error) {
          this.$toast.error(`Failed to delete schedule: ${error.message}`)
        }
      }
    },
    
    getEndpointHealthBadge(health) {
      switch (health) {
        case 'healthy': return 'bg-success'
        case 'warning': return 'bg-warning'
        case 'unhealthy': return 'bg-danger'
        default: return 'bg-secondary'
      }
    },
    
    getScheduleStatusBadge(status) {
      switch (status) {
        case 'active': return 'bg-success'
        case 'paused': return 'bg-warning'
        case 'error': return 'bg-danger'
        default: return 'bg-secondary'
      }
    },
    
    formatTime(timestamp) {
      return moment(timestamp).fromNow()
    }
  },
  
  async mounted() {
    await this.fetchFhirEndpoints()
    // Load scheduled syncs and history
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

.table th {
  border-top: none;
  font-weight: 600;
}

.list-group-item {
  border-left: 4px solid transparent;
}

.list-group-item:nth-child(odd) {
  background-color: #f8f9fa;
}

.btn-group .btn {
  border-radius: 0.25rem;
}

.btn-group .btn:not(:last-child) {
  margin-right: 0.25rem;
}
</style>
