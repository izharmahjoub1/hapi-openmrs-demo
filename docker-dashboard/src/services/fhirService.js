import axios from 'axios'

const FHIR_API_BASE_URL = process.env.VUE_APP_FHIR_API_URL || '/api/fhir'

const fhirApi = axios.create({
  baseURL: FHIR_API_BASE_URL,
  timeout: 30000,
  headers: {
    'Content-Type': 'application/fhir+json',
    'Accept': 'application/fhir+json'
  }
})

export default {
  // FHIR Endpoint Discovery
  async scanEndpoints() {
    try {
      const response = await fhirApi.get('/endpoints/scan')
      return response.data.endpoints || []
    } catch (error) {
      console.error('Error scanning FHIR endpoints:', error)
      throw new Error('Failed to scan FHIR endpoints')
    }
  },

  async getEndpoints() {
    try {
      const response = await fhirApi.get('/endpoints')
      return response.data.endpoints || []
    } catch (error) {
      console.error('Error fetching FHIR endpoints:', error)
      throw new Error('Failed to fetch FHIR endpoints')
    }
  },

  async testEndpoint(endpointUrl) {
    try {
      const response = await fhirApi.post('/endpoints/test', { url: endpointUrl })
      return response.data
    } catch (error) {
      console.error('Error testing FHIR endpoint:', error)
      throw new Error('Failed to test FHIR endpoint')
    }
  },

  // FHIR Server Operations
  async getFhirServerInfo(serverUrl) {
    try {
      const response = await fhirApi.get(`/server/info?url=${encodeURIComponent(serverUrl)}`)
      return response.data
    } catch (error) {
      console.error('Error fetching FHIR server info:', error)
      throw new Error('Failed to fetch FHIR server information')
    }
  },

  async getFhirServerHealth(serverUrl) {
    try {
      const response = await fhirApi.get(`/server/health?url=${encodeURIComponent(serverUrl)}`)
      return response.data
    } catch (error) {
      console.error('Error checking FHIR server health:', error)
      throw new Error('Failed to check FHIR server health')
    }
  },

  // Data Synchronization
  async syncData(source, target, options = {}) {
    try {
      const response = await fhirApi.post('/sync', {
        source,
        target,
        options: {
          resources: options.resources || ['Patient', 'Observation', 'Condition', 'MedicationRequest'],
          batchSize: options.batchSize || 100,
          ...options
        }
      })
      return response.data
    } catch (error) {
      console.error('Error syncing FHIR data:', error)
      throw new Error('Failed to sync FHIR data')
    }
  },

  async getSyncStatus(syncId) {
    try {
      const response = await fhirApi.get(`/sync/${syncId}/status`)
      return response.data
    } catch (error) {
      console.error('Error fetching sync status:', error)
      throw new Error('Failed to fetch sync status')
    }
  },

  async getLastSyncTime() {
    try {
      const response = await fhirApi.get('/sync/last')
      return response.data.timestamp
    } catch (error) {
      console.error('Error fetching last sync time:', error)
      return null
    }
  },

  async getSyncHistory(limit = 10) {
    try {
      const response = await fhirApi.get(`/sync/history?limit=${limit}`)
      return response.data.history || []
    } catch (error) {
      console.error('Error fetching sync history:', error)
      throw new Error('Failed to fetch sync history')
    }
  },

  // OpenMRS Integration
  async syncOpenmrsToFhir(options = {}) {
    try {
      const response = await fhirApi.post('/sync/openmrs-to-fhir', {
        options: {
          patientIds: options.patientIds || [],
          resourceTypes: options.resourceTypes || ['Patient', 'Observation', 'Encounter'],
          batchSize: options.batchSize || 50,
          ...options
        }
      })
      return response.data
    } catch (error) {
      console.error('Error syncing OpenMRS to FHIR:', error)
      throw new Error('Failed to sync OpenMRS to FHIR')
    }
  },

  async syncFhirToOpenmrs(options = {}) {
    try {
      const response = await fhirApi.post('/sync/fhir-to-openmrs', {
        options: {
          patientIds: options.patientIds || [],
          resourceTypes: options.resourceTypes || ['Patient', 'Observation', 'Encounter'],
          batchSize: options.batchSize || 50,
          ...options
        }
      })
      return response.data
    } catch (error) {
      console.error('Error syncing FHIR to OpenMRS:', error)
      throw new Error('Failed to sync FHIR to OpenMRS')
    }
  },

  // Resource Management
  async getResourceCount(serverUrl, resourceType) {
    try {
      const response = await fhirApi.get(`/resources/count?url=${encodeURIComponent(serverUrl)}&type=${resourceType}`)
      return response.data.count
    } catch (error) {
      console.error('Error fetching resource count:', error)
      throw new Error('Failed to fetch resource count')
    }
  },

  async searchResources(serverUrl, resourceType, searchParams = {}) {
    try {
      const response = await fhirApi.post(`/resources/search`, {
        url: serverUrl,
        resourceType,
        searchParams
      })
      return response.data
    } catch (error) {
      console.error('Error searching resources:', error)
      throw new Error('Failed to search resources')
    }
  },

  // Configuration
  async getFhirConfiguration() {
    try {
      const response = await fhirApi.get('/configuration')
      return response.data
    } catch (error) {
      console.error('Error fetching FHIR configuration:', error)
      throw new Error('Failed to fetch FHIR configuration')
    }
  },

  async updateFhirConfiguration(config) {
    try {
      const response = await fhirApi.put('/configuration', config)
      return response.data
    } catch (error) {
      console.error('Error updating FHIR configuration:', error)
      throw new Error('Failed to update FHIR configuration')
    }
  },

  // Scheduled Sync
  async createScheduledSync(schedule) {
    try {
      const response = await fhirApi.post('/sync/schedule', schedule)
      return response.data
    } catch (error) {
      console.error('Error creating scheduled sync:', error)
      throw new Error('Failed to create scheduled sync')
    }
  },

  async getScheduledSyncs() {
    try {
      const response = await fhirApi.get('/sync/schedule')
      return response.data.schedules || []
    } catch (error) {
      console.error('Error fetching scheduled syncs:', error)
      throw new Error('Failed to fetch scheduled syncs')
    }
  },

  async updateScheduledSync(scheduleId, schedule) {
    try {
      const response = await fhirApi.put(`/sync/schedule/${scheduleId}`, schedule)
      return response.data
    } catch (error) {
      console.error('Error updating scheduled sync:', error)
      throw new Error('Failed to update scheduled sync')
    }
  },

  async deleteScheduledSync(scheduleId) {
    try {
      const response = await fhirApi.delete(`/sync/schedule/${scheduleId}`)
      return response.data
    } catch (error) {
      console.error('Error deleting scheduled sync:', error)
      throw new Error('Failed to delete scheduled sync')
    }
  },

  // Validation
  async validateResource(resource) {
    try {
      const response = await fhirApi.post('/validate', resource)
      return response.data
    } catch (error) {
      console.error('Error validating resource:', error)
      throw new Error('Failed to validate resource')
    }
  },

  // Statistics
  async getSyncStatistics() {
    try {
      const response = await fhirApi.get('/statistics')
      return response.data
    } catch (error) {
      console.error('Error fetching sync statistics:', error)
      throw new Error('Failed to fetch sync statistics')
    }
  }
}
