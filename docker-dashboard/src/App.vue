<template>
  <div id="app">
    <!-- Header -->
    <header class="navbar navbar-expand-lg navbar-dark bg-primary">
      <div class="container-fluid">
        <div class="navbar-brand d-flex align-items-center">
          <img 
            src="./assets/mohim-logo.png" 
            alt="MOHIM Logo" 
            class="me-2" 
            style="height: 40px; width: auto;"
            @error="handleLogoError"
          >
          <span class="fw-bold">Docker Networks Dashboard</span>
        </div>
        
        <div class="navbar-nav ms-auto">
          <div class="nav-item d-flex align-items-center">
            <span class="badge bg-success me-2" v-if="globalHealth === 'healthy'">
              🟢 All Networks Healthy
            </span>
            <span class="badge bg-warning me-2" v-else-if="globalHealth === 'warning'">
              🟡 Some Issues Detected
            </span>
            <span class="badge bg-danger me-2" v-else>
              🔴 Critical Issues
            </span>
            
            <small class="text-light">
              Last FHIR Sync: {{ lastFhirSync || 'Never' }}
            </small>
          </div>
        </div>
      </div>
    </header>

    <!-- Main Content -->
    <main class="container-fluid py-4">
      <router-view />
    </main>

    <!-- Footer -->
    <footer class="bg-light border-top mt-5">
      <div class="container-fluid py-3">
        <div class="row">
          <div class="col-md-6">
            <small class="text-muted">
              Docker Networks Dashboard v1.0.0 | 
              <a href="#" @click="showHelp">Documentation</a> | 
              <a href="#" @click="showAbout">About</a>
            </small>
          </div>
          <div class="col-md-6 text-end">
            <small class="text-muted">
              Last Updated: {{ new Date().toLocaleString() }}
            </small>
          </div>
        </div>
      </div>
    </footer>

    <!-- Help Modal -->
    <div class="modal fade" id="helpModal" tabindex="-1">
      <div class="modal-dialog modal-lg">
        <div class="modal-content">
          <div class="modal-header">
            <h5 class="modal-title">Dashboard Help</h5>
            <button type="button" class="btn-close" data-bs-dismiss="modal"></button>
          </div>
          <div class="modal-body">
            <h6>Network Management</h6>
            <p>Click on network panels to expand and view container details. Use the refresh button to update status.</p>
            
            <h6>Container Configuration</h6>
            <p>Click the edit button on any container to modify environment variables and ports. Changes are applied safely without breaking network communication.</p>
            
            <h6>FHIR Integration</h6>
            <p>Use the FHIR controls to sync data between OpenMRS and HAPI FHIR, or scan for new FHIR endpoints.</p>
            
            <h6>Logs & History</h6>
            <p>View all actions and changes in the logs section with timestamps and results.</p>
          </div>
        </div>
      </div>
    </div>

    <!-- About Modal -->
    <div class="modal fade" id="aboutModal" tabindex="-1">
      <div class="modal-dialog">
        <div class="modal-content">
          <div class="modal-header">
            <h5 class="modal-title">About Docker Networks Dashboard</h5>
            <button type="button" class="btn-close" data-bs-dismiss="modal"></button>
          </div>
          <div class="modal-body">
            <p><strong>Version:</strong> 1.0.0</p>
            <p><strong>Purpose:</strong> Central configuration dashboard for Docker networks and FHIR integration</p>
            <p><strong>Features:</strong></p>
            <ul>
              <li>4-Network Architecture Management</li>
              <li>Container Health Monitoring</li>
              <li>Dynamic Configuration Management</li>
              <li>FHIR Integration Controls</li>
              <li>Real-time Logs and History</li>
            </ul>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
import { mapGetters, mapActions } from 'vuex'

export default {
  name: 'App',
  computed: {
    ...mapGetters(['globalHealth', 'lastFhirSync'])
  },
  methods: {
    ...mapActions(['fetchGlobalHealth', 'fetchLastFhirSync']),
    handleLogoError(event) {
      // Fallback if logo is not found
      event.target.style.display = 'none'
    },
    showHelp() {
      new bootstrap.Modal(document.getElementById('helpModal')).show()
    },
    showAbout() {
      new bootstrap.Modal(document.getElementById('aboutModal')).show()
    }
  },
  mounted() {
    this.fetchGlobalHealth()
    this.fetchLastFhirSync()
    
    // Auto-refresh every 30 seconds
    setInterval(() => {
      this.fetchGlobalHealth()
      this.fetchLastFhirSync()
    }, 30000)
  }
}
</script>

<style>
#app {
  font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
  min-height: 100vh;
  display: flex;
  flex-direction: column;
}

main {
  flex: 1;
}

.navbar-brand img {
  filter: brightness(0) invert(1);
}

.badge {
  font-size: 0.75rem;
}

.modal-body h6 {
  color: #0d6efd;
  margin-top: 1rem;
}

.modal-body h6:first-child {
  margin-top: 0;
}
</style>
