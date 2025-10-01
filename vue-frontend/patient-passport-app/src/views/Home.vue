<template>
  <div class="px-4 py-6 sm:px-0">
    <!-- Hero Section -->
    <div class="text-center mb-8">
      <h1 class="text-4xl font-bold text-gray-900 mb-4">
        International Patient Passport
      </h1>
      <p class="text-xl text-gray-600 mb-8">
        Generate FHIR IPS-compliant patient summaries for seamless healthcare continuity
      </p>
    </div>

    <!-- Patient Search Section -->
    <div class="max-w-2xl mx-auto mb-8">
      <div class="card">
        <div class="flex items-center justify-between mb-4">
          <h2 class="text-2xl font-semibold text-gray-900">
            Select Patient
          </h2>
          <button @click="syncFromFHIR" class="btn-primary" :disabled="loading">
            {{ loading ? 'Syncing…' : 'Sync from OpenMRS FHIR' }}
          </button>
        </div>

        <!-- Sync info display -->
        <div v-if="lastSyncInfo" class="text-sm text-gray-600 mb-2">
          <span class="mr-2">Total Patients: <strong>{{ lastSyncInfo.totalPatients ?? '—' }}</strong></span>
          <span>Last Sync: <strong>{{ formatDateTime(lastSyncInfo.syncedAt) }}</strong></span>
        </div>
        
        <!-- Search Input -->
        <div class="mb-4">
          <label for="patient-search" class="block text-sm font-medium text-gray-700 mb-2">
            Search for a patient
          </label>
          <input
            id="patient-search"
            v-model="searchQuery"
            type="text"
            placeholder="Enter patient name or ID..."
            class="input-field"
            @input="searchPatients"
          />
        </div>

        <!-- Loading State -->
        <div v-if="loading" class="text-center py-4">
          <div class="inline-block animate-spin rounded-full h-6 w-6 border-b-2 border-primary-600"></div>
          <span class="ml-2 text-gray-600">Loading patients...</span>
        </div>

        <!-- Error State -->
        <div v-if="error" class="bg-red-50 border border-red-200 rounded-md p-4 mb-4">
          <p class="text-red-800">{{ error }}</p>
        </div>

        <!-- Patient List -->
        <div v-if="filteredPatients.length > 0" class="space-y-2">
          <h3 class="text-lg font-medium text-gray-900 mb-2">
            Available Patients
          </h3>
          <div
            v-for="patient in filteredPatients"
            :key="patient.id"
            class="border border-gray-200 rounded-lg p-4 hover:bg-gray-50 cursor-pointer transition-colors"
            @click="selectPatient(patient)"
          >
            <div class="flex justify-between items-start">
              <div>
                <h4 class="font-medium text-gray-900">{{ patient.name }}</h4>
                <p class="text-sm text-gray-600">
                  ID: {{ patient.id }} | 
                  {{ patient.gender }} | 
                  {{ patient.birthDate || 'Birth date unknown' }}
                </p>
              </div>
              <button class="btn-primary text-sm">
                View Passport
              </button>
            </div>
          </div>
        </div>

        <!-- No Results -->
        <div v-if="!loading && !error && filteredPatients.length === 0 && searchQuery" class="text-center py-4">
          <p class="text-gray-500">No patients found matching "{{ searchQuery }}"</p>
        </div>

        <!-- Load All Patients Button -->
        <div v-if="!loading && !error && filteredPatients.length === 0 && !searchQuery" class="text-center">
          <button @click="loadAllPatients" class="btn-primary">
            Load All Patients
          </button>
        </div>

        <!-- Create Patient Form -->
        <div class="mt-6 border-t border-gray-200 pt-4">
          <h3 class="text-lg font-medium text-gray-900 mb-2">Create Patient</h3>
          <div class="grid grid-cols-1 md:grid-cols-3 gap-3">
            <input v-model="form.name" type="text" placeholder="Full Name" class="input-field" />
            <select v-model="form.gender" class="input-field">
              <option value="" disabled>Select Gender</option>
              <option value="female">female</option>
              <option value="male">male</option>
              <option value="other">other</option>
              <option value="unknown">unknown</option>
            </select>
            <input v-model="form.birthDate" type="date" class="input-field" />
          </div>
          <div class="text-right mt-3">
            <button @click="onCreatePatient" class="btn-primary" :disabled="creating">
              {{ creating ? 'Creating…' : 'Create Patient' }}
            </button>
          </div>
        </div>
      </div>
    </div>

    <!-- Features Section -->
    <div class="grid grid-cols-1 md:grid-cols-3 gap-6 max-w-4xl mx-auto">
      <div class="card text-center">
        <div class="text-primary-600 mb-4">
          <svg class="w-12 h-12 mx-auto" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z"></path>
          </svg>
        </div>
        <h3 class="text-lg font-semibold text-gray-900 mb-2">FHIR IPS Compliant</h3>
        <p class="text-gray-600">Generates bundles conforming to the International Patient Summary profile</p>
      </div>

      <div class="card text-center">
        <div class="text-primary-600 mb-4">
          <svg class="w-12 h-12 mx-auto" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 10v6m0 0l-3-3m3 3l3-3m2 8H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z"></path>
          </svg>
        </div>
        <h3 class="text-lg font-semibold text-gray-900 mb-2">Multiple Formats</h3>
        <p class="text-gray-600">Export patient summaries as JSON bundles or PDF documents</p>
      </div>

      <div class="card text-center">
        <div class="text-primary-600 mb-4">
          <svg class="w-12 h-12 mx-auto" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M8.684 13.342C8.886 12.938 9 12.482 9 12c0-.482-.114-.938-.316-1.342m0 2.684a3 3 0 110-2.684m0 2.684l6.632 3.316m-6.632-6l6.632-3.316m0 0a3 3 0 105.367-2.684 3 3 0 00-5.367 2.684zm0 9.316a3 3 0 105.367 2.684 3 3 0 00-5.367-2.684z"></path>
          </svg>
        </div>
        <h3 class="text-lg font-semibold text-gray-900 mb-2">Interoperable</h3>
        <p class="text-gray-600">Share patient data with any FHIR-compliant healthcare system</p>
      </div>
    </div>
  </div>
</template>

<script>
import { patientService } from '../services/api'

export default {
  name: 'Home',
  data() {
    return {
      patients: [],
      filteredPatients: [],
      searchQuery: '',
      loading: false,
      error: null,
      lastSyncInfo: null,
      syncTimer: null,
      form: { name: '', gender: '', birthDate: '' },
      creating: false
    }
  },
  methods: {
    formatDateTime(iso) {
      if (!iso) return '—'
      try {
        const d = new Date(iso)
        return d.toLocaleString()
      } catch {
        return iso
      }
    },
    async syncFromFHIR() {
      this.loading = true
      this.error = null
      try {
        const info = await patientService.syncFHIR()
        this.lastSyncInfo = info
        await this.loadAllPatients()
        if (window.$toast) window.$toast({ message: 'Sync completed successfully' })
      } catch (error) {
        this.error = 'Sync failed. Please check backend/FHIR connectivity.'
        if (window.$toast) window.$toast({ message: 'Sync failed', type: 'error' })
      } finally {
        this.loading = false
      }
    },
    async loadAllPatients() {
      this.loading = true
      this.error = null
      
      try {
        this.patients = await patientService.getPatients()
        this.filteredPatients = this.patients
        if (!this.searchQuery && window.$toast) {
          window.$toast({ message: `Loaded ${this.filteredPatients.length} patients` })
        }
      } catch (error) {
        this.error = 'Failed to load patients. Please check if the backend service is running.'
        console.error('Error loading patients:', error)
        if (window.$toast) window.$toast({ message: 'Failed to load patients', type: 'error' })
      } finally {
        this.loading = false
      }
    },

    searchPatients() {
      if (!this.searchQuery.trim()) {
        this.filteredPatients = this.patients
        return
      }

      const query = this.searchQuery.toLowerCase()
      this.filteredPatients = this.patients.filter(patient => 
        patient.name.toLowerCase().includes(query) ||
        patient.id.toLowerCase().includes(query)
      )
    },

    selectPatient(patient) {
      this.$router.push(`/patient/${patient.id}`)
    },

    async onCreatePatient() {
      if (!this.form.name) {
        this.error = 'Name is required'
        return
      }
      this.creating = true
      this.error = null
      try {
        await patientService.createPatient({
          name: this.form.name,
          gender: this.form.gender || undefined,
          birthDate: this.form.birthDate || undefined
        })
        this.form = { name: '', gender: '', birthDate: '' }
        await this.syncFromFHIR()
      } catch (e) {
        this.error = 'Failed to create patient.'
      } finally {
        this.creating = false
      }
    }
  },

  mounted() {
    // Auto-load patients on component mount
    this.loadAllPatients()

    // Periodic auto-sync every 5 minutes
    this.syncTimer = setInterval(async () => {
      try {
        const info = await patientService.syncFHIR()
        this.lastSyncInfo = info
        await this.loadAllPatients()
      } catch (e) {
        // silent fail for periodic sync
      }
    }, 5 * 60 * 1000)
  },
  beforeUnmount() {
    if (this.syncTimer) {
      clearInterval(this.syncTimer)
    }
  }
}
</script>
