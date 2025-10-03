<template>
  <div class="logs">
    <div class="row mb-4">
      <div class="col-12">
        <h1 class="h3 mb-0">Logs & Actions History</h1>
        <p class="text-muted">View all system logs, container actions, and configuration changes</p>
      </div>
    </div>

    <!-- Filters and Controls -->
    <div class="row mb-4">
      <div class="col-md-4">
        <div class="input-group">
          <span class="input-group-text"><i class="bi bi-search"></i></span>
          <input 
            type="text" 
            class="form-control" 
            placeholder="Search logs..."
            v-model="searchQuery"
          >
        </div>
      </div>
      <div class="col-md-3">
        <select class="form-select" v-model="typeFilter">
          <option value="">All Types</option>
          <option value="info">Info</option>
          <option value="success">Success</option>
          <option value="warning">Warning</option>
          <option value="error">Error</option>
        </select>
      </div>
      <div class="col-md-3">
        <select class="form-select" v-model="actionFilter">
          <option value="">All Actions</option>
          <option value="restart_container">Restart Container</option>
          <option value="stop_container">Stop Container</option>
          <option value="update_container_config">Update Config</option>
          <option value="fhir_sync">FHIR Sync</option>
          <option value="scan_fhir_endpoints">Scan Endpoints</option>
        </select>
      </div>
      <div class="col-md-2">
        <div class="btn-group w-100">
          <button 
            class="btn btn-outline-primary"
            @click="refreshLogs"
            :disabled="loading"
          >
            <i class="bi bi-arrow-clockwise"></i>
          </button>
          <button 
            class="btn btn-outline-danger"
            @click="clearLogs"
          >
            <i class="bi bi-trash"></i>
          </button>
        </div>
      </div>
    </div>

    <!-- Logs Display -->
    <div class="row">
      <div class="col-12">
        <div class="card">
          <div class="card-header d-flex justify-content-between align-items-center">
            <h5 class="mb-0">System Logs ({{ filteredLogs.length }})</h5>
            <div class="form-check form-switch">
              <input 
                class="form-check-input" 
                type="checkbox" 
                id="autoScroll"
                v-model="autoScroll"
              >
              <label class="form-check-label" for="autoScroll">
                Auto Scroll
              </label>
            </div>
          </div>
          <div class="card-body p-0">
            <div 
              ref="logsContainer"
              class="logs-container"
              style="height: 500px; overflow-y: auto; background-color: #1e1e1e; color: #d4d4d4; font-family: 'Courier New', monospace;"
            >
              <div v-if="filteredLogs.length === 0" class="text-center py-5">
                <i class="bi bi-file-text fs-1 text-muted"></i>
                <p class="text-muted mt-2">No logs found matching your criteria.</p>
              </div>
              <div v-else>
                <div 
                  v-for="log in filteredLogs" 
                  :key="log.id"
                  class="log-entry p-2 border-bottom"
                  :class="getLogEntryClass(log.type)"
                >
                  <div class="d-flex justify-content-between align-items-start">
                    <div class="flex-grow-1">
                      <div class="d-flex align-items-center mb-1">
                        <span class="badge me-2" :class="getLogTypeBadge(log.type)">
                          {{ log.type.toUpperCase() }}
                        </span>
                        <span class="text-muted small">{{ formatTime(log.timestamp) }}</span>
                        <span class="ms-2 fw-bold">{{ log.action.replace(/_/g, ' ').toUpperCase() }}</span>
                      </div>
                      <div class="log-message">{{ log.message }}</div>
                      <div v-if="log.details" class="log-details mt-1">
                        <details>
                          <summary class="text-muted small">Details</summary>
                          <pre class="mt-2 small">{{ JSON.stringify(log.details, null, 2) }}</pre>
                        </details>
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

    <!-- Log Statistics -->
    <div class="row mt-4">
      <div class="col-md-3">
        <div class="card bg-primary text-white">
          <div class="card-body text-center">
            <h4 class="mb-1">{{ logStats.total }}</h4>
            <small>Total Logs</small>
          </div>
        </div>
      </div>
      <div class="col-md-3">
        <div class="card bg-success text-white">
          <div class="card-body text-center">
            <h4 class="mb-1">{{ logStats.success }}</h4>
            <small>Success</small>
          </div>
        </div>
      </div>
      <div class="col-md-3">
        <div class="card bg-warning text-white">
          <div class="card-body text-center">
            <h4 class="mb-1">{{ logStats.warning }}</h4>
            <small>Warnings</small>
          </div>
        </div>
      </div>
      <div class="col-md-3">
        <div class="card bg-danger text-white">
          <div class="card-body text-center">
            <h4 class="mb-1">{{ logStats.error }}</h4>
            <small>Errors</small>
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
  name: 'Logs',
  data() {
    return {
      searchQuery: '',
      typeFilter: '',
      actionFilter: '',
      autoScroll: true
    }
  },
  
  computed: {
    ...mapGetters(['logs', 'loading']),
    
    filteredLogs() {
      let filtered = this.logs
      
      if (this.searchQuery) {
        const query = this.searchQuery.toLowerCase()
        filtered = filtered.filter(log => 
          log.message.toLowerCase().includes(query) ||
          log.action.toLowerCase().includes(query)
        )
      }
      
      if (this.typeFilter) {
        filtered = filtered.filter(log => log.type === this.typeFilter)
      }
      
      if (this.actionFilter) {
        filtered = filtered.filter(log => log.action === this.actionFilter)
      }
      
      return filtered
    },
    
    logStats() {
      const stats = {
        total: this.logs.length,
        success: 0,
        warning: 0,
        error: 0
      }
      
      this.logs.forEach(log => {
        switch (log.type) {
          case 'success':
            stats.success++
            break
          case 'warning':
            stats.warning++
            break
          case 'error':
            stats.error++
            break
        }
      })
      
      return stats
    }
  },
  
  methods: {
    ...mapActions(['clearLogs']),
    
    getLogTypeBadge(type) {
      switch (type) {
        case 'success': return 'bg-success'
        case 'warning': return 'bg-warning'
        case 'error': return 'bg-danger'
        case 'info': return 'bg-info'
        default: return 'bg-secondary'
      }
    },
    
    getLogEntryClass(type) {
      switch (type) {
        case 'success': return 'border-success'
        case 'warning': return 'border-warning'
        case 'error': return 'border-danger'
        case 'info': return 'border-info'
        default: return 'border-secondary'
      }
    },
    
    formatTime(timestamp) {
      return moment(timestamp).format('YYYY-MM-DD HH:mm:ss')
    },
    
    refreshLogs() {
      // Refresh logs from store
      this.$toast.info('Logs refreshed')
    },
    
    scrollToBottom() {
      if (this.autoScroll && this.$refs.logsContainer) {
        this.$refs.logsContainer.scrollTop = this.$refs.logsContainer.scrollHeight
      }
    }
  },
  
  watch: {
    filteredLogs() {
      this.$nextTick(() => {
        this.scrollToBottom()
      })
    }
  },
  
  mounted() {
    this.scrollToBottom()
  }
}
</script>

<style scoped>
.logs-container {
  font-size: 0.875rem;
  line-height: 1.4;
}

.log-entry {
  transition: background-color 0.2s ease;
}

.log-entry:hover {
  background-color: rgba(255, 255, 255, 0.05);
}

.log-message {
  word-break: break-word;
}

.log-details pre {
  background-color: rgba(0, 0, 0, 0.3);
  border: 1px solid rgba(255, 255, 255, 0.1);
  border-radius: 0.25rem;
  padding: 0.5rem;
  margin: 0;
  color: #d4d4d4;
}

.badge {
  font-size: 0.7rem;
}

details summary {
  cursor: pointer;
  user-select: none;
}

details summary:hover {
  color: #fff;
}

.card {
  transition: transform 0.2s ease-in-out;
}

.card:hover {
  transform: translateY(-2px);
}
</style>
