<template>
  <div class="px-4 py-6 sm:px-0">
    <!-- Header -->
    <div class="mb-6">
      <button @click="$router.push('/')" class="btn-secondary mb-4">
        ← Back to Patient Search
      </button>
      
      <div class="flex justify-between items-start">
        <div>
          <h1 class="text-3xl font-bold text-gray-900">
            International Patient Passport
          </h1>
          <p class="text-lg text-gray-600 mt-2">
            {{ patientName || `Patient ID: ${patientId}` }}
          </p>
        </div>
        
        <!-- Action Buttons -->
        <div class="flex space-x-3">
          <button @click="downloadJSON" class="btn-secondary" :disabled="loading">
            <svg class="w-4 h-4 mr-2 inline" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 10v6m0 0l-3-3m3 3l3-3"></path>
            </svg>
            Download JSON
          <button @click="syncFromFHIR" class="btn-primary" :disabled="loading || syncing">
            <svg v-if="!syncing" class="w-4 h-4 mr-2 inline" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M4 4v5h.582m15.356 2A8.001 8.001 0 004.582 9m0 0H9m11 11v-5h-.581m0 0a8.003 8.003 0 01-15.357-2m15.357 2H15"></path>
            </svg>
            <svg v-else class="w-4 h-4 mr-2 inline animate-spin" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M4 4v5h.582m15.356 2A8.001 8.001 0 004.582 9m0 0H9m11 11v-5h-.581m0 0a8.003 8.003 0 01-15.357-2m15.357 2H15"></path>
            </svg>
            {{ syncing ? "Syncing..." : "Sync from OpenMRS FHIR" }}
          </button>
          </button>
          
          <button @click="downloadPDF" class="btn-secondary" :disabled="loading">
            <svg class="w-4 h-4 mr-2 inline" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M7 21h10a2 2 0 002-2V9.414a1 1 0 00-.293-.707l-5.414-5.414A1 1 0 0012.586 3H7a2 2 0 00-2 2v14a2 2 0 002 2z"></path>
            </svg>
            Download PDF
          </button>
          
          <button @click="analyzeIPSFields" class="btn-secondary" :disabled="loading">
            <svg class="w-4 h-4 mr-2 inline" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 19v-6a2 2 0 00-2-2H5a2 2 0 00-2 2v6a2 2 0 002 2h2a2 2 0 002-2zm0 0V9a2 2 0 012-2h2a2 2 0 012 2v10m-6 0a2 2 0 002 2h2a2 2 0 002-2m0 0V5a2 2 0 012-2h2a2 2 0 012 2v14a2 2 0 01-2 2h-2a2 2 0 01-2-2z"></path>
            </svg>
            Analyze IPS Fields
          </button>
          
          <button @click="showExportModal = true" class="btn-primary" :disabled="loading">
            <svg class="w-4 h-4 mr-2 inline" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M8.684 13.342C8.886 12.938 9 12.482 9 12c0-.482-.114-.938-.316-1.342m0 2.684a3 3 0 110-2.684m0 2.684l6.632 3.316m-6.632-6l6.632-3.316m0 0a3 3 0 105.367-2.684 3 3 0 00-5.367 2.684zm0 9.316a3 3 0 105.367 2.684 3 3 0 00-5.367-2.684z"></path>
            </svg>
            Export to FHIR
          </button>
        </div>
      </div>
    </div>

    <!-- Loading State -->
    <div v-if="loading" class="text-center py-12">
      <div class="inline-block animate-spin rounded-full h-8 w-8 border-b-2 border-primary-600"></div>
      <p class="mt-4 text-gray-600">Loading patient passport...</p>
    </div>

    <!-- Error State -->
    <div v-if="error" class="bg-red-50 border border-red-200 rounded-md p-4 mb-6">
      <p class="text-red-800">{{ error }}</p>
    </div>

    <!-- Patient Passport Content -->
    <div v-if="patient && !loading" class="space-y-6">
      <!-- Patient Demographics -->
      <div class="card">
        <h2 class="text-xl font-semibold text-gray-900 mb-4">Patient Demographics</h2>
        <div class="grid grid-cols-1 md:grid-cols-2 gap-4">
          <div>
            <label class="block text-sm font-medium text-gray-700">Name</label>
            <p class="mt-1 text-sm text-gray-900">{{ patientName || 'Unknown' }}</p>
          </div>
          <div>
            <label class="block text-sm font-medium text-gray-700">Patient ID</label>
            <p class="mt-1 text-sm text-gray-900">{{ patientId }}</p>
          </div>
          <div>
            <label class="block text-sm font-medium text-gray-700">Gender</label>
            <p class="mt-1 text-sm text-gray-900">{{ patientGender || 'Unknown' }}</p>
          </div>
          <div>
            <label class="block text-sm font-medium text-gray-700">Date of Birth</label>
            <p class="mt-1 text-sm text-gray-900">{{ patientBirthDate || 'Unknown' }}</p>
          </div>
        </div>
      </div>

      <!-- Clinical Data Section -->
      <div v-if="clinicalSummary" class="space-y-6">
        <!-- Vaccination History -->
        <div v-if="clinicalSummary.vaccinations && clinicalSummary.vaccinations.length > 0" class="card">
          <h2 class="text-xl font-semibold text-gray-900 mb-4">Vaccination History</h2>
          <div class="space-y-3">
            <div v-for="vaccination in clinicalSummary.vaccinations" :key="vaccination.id" 
                 class="bg-gray-50 rounded-lg p-4 border-l-4 border-indigo-500">
              <div class="flex justify-between items-start">
                <div>
                  <h3 class="text-lg font-medium text-gray-900">{{ vaccination.vaccineType }}</h3>
                  <p class="text-sm text-gray-600">Status: {{ vaccination.status }}</p>
                  <p v-if="vaccination.series" class="text-sm text-gray-600">Series: {{ vaccination.series }}</p>
                </div>
                <div class="text-right">
                  <p class="text-sm text-gray-500">Date: {{ formatDate(vaccination.immunizationDate || vaccination.effectiveDateTime) }}</p>
                </div>
              </div>
            </div>
          </div>
        </div>

        <!-- Medical Conditions -->
        <div v-if="clinicalSummary.conditions && clinicalSummary.conditions.length > 0" class="card">
          <h2 class="text-xl font-semibold text-gray-900 mb-4">Medical Conditions</h2>
          <div class="space-y-3">
            <div v-for="condition in clinicalSummary.conditions" :key="condition.id" 
                 class="bg-gray-50 rounded-lg p-4 border-l-4 border-blue-500">
              <div class="flex justify-between items-start">
                <div>
                  <h3 class="text-lg font-medium text-gray-900">{{ condition.code }}</h3>
                  <p class="text-sm text-gray-600">Status: {{ condition.clinicalStatus }}</p>
                  <p class="text-sm text-gray-600">Verified: {{ condition.verificationStatus }}</p>
                </div>
                <div class="text-right">
                  <p class="text-sm text-gray-500">Since: {{ formatDate(condition.onsetDateTime) }}</p>
                  <p class="text-sm text-gray-500">Recorded: {{ formatDate(condition.recordedDate) }}</p>
                </div>
              </div>
            </div>
          </div>
        </div>

        <!-- Current Medications -->
        <div v-if="clinicalSummary.medications && clinicalSummary.medications.length > 0" class="card">
          <h2 class="text-xl font-semibold text-gray-900 mb-4">Current Medications</h2>
          <div class="space-y-3">
            <div v-for="medication in clinicalSummary.medications" :key="medication.id" 
                 class="bg-gray-50 rounded-lg p-4 border-l-4 border-green-500">
              <div class="flex justify-between items-start">
                <div>
                  <h3 class="text-lg font-medium text-gray-900">{{ medication.medication }}</h3>
                  <p class="text-sm text-gray-600">Status: {{ medication.status }}</p>
                  <div v-if="medication.dosageInstruction && medication.dosageInstruction.length > 0">
                    <p class="text-sm text-gray-600 mt-2">Dosage Instructions:</p>
                    <ul class="text-sm text-gray-600 ml-4">
                      <li v-for="(dosage, index) in medication.dosageInstruction" :key="index">
                        {{ dosage.text }}
                        <span v-if="dosage.dose">
                          ({{ dosage.dose.value }} {{ dosage.dose.unit }})
                        </span>
                      </li>
                    </ul>
                  </div>
                </div>
                <div class="text-right">
                  <p class="text-sm text-gray-500">Prescribed: {{ formatDate(medication.authoredOn) }}</p>
                </div>
              </div>
            </div>
          </div>
        </div>

        <!-- Vital Signs -->
        <div v-if="clinicalSummary.vital_signs && clinicalSummary.vital_signs.length > 0" class="card">
          <h2 class="text-xl font-semibold text-gray-900 mb-4">Recent Vital Signs</h2>
          <div class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
            <div v-for="vital in clinicalSummary.vital_signs" :key="vital.id" 
                 class="bg-gray-50 rounded-lg p-4 border-l-4 border-yellow-500">
              <h3 class="text-lg font-medium text-gray-900">{{ vital.code }}</h3>
              <div v-if="vital.value" class="mt-2">
                <span class="text-2xl font-bold text-gray-900">{{ vital.value.value }}</span>
                <span class="text-sm text-gray-600 ml-1">{{ vital.value.unit }}</span>
              </div>
              <p class="text-sm text-gray-500 mt-2">{{ formatDate(vital.effectiveDateTime) }}</p>
              <p v-if="vital.interpretation" class="text-sm text-gray-600">
                Interpretation: {{ vital.interpretation }}
              </p>
            </div>
          </div>
        </div>

        <!-- Laboratory Results -->
        <div v-if="clinicalSummary.lab_results && clinicalSummary.lab_results.length > 0" class="card">
          <h2 class="text-xl font-semibold text-gray-900 mb-4">Laboratory Results</h2>
          <div class="space-y-3">
            <div v-for="lab in clinicalSummary.lab_results" :key="lab.id" 
                 class="bg-gray-50 rounded-lg p-4 border-l-4 border-purple-500">
              <div class="flex justify-between items-start">
                <div>
                  <h3 class="text-lg font-medium text-gray-900">{{ lab.code }}</h3>
                  <div v-if="lab.value" class="mt-2">
                    <span class="text-xl font-bold text-gray-900">{{ lab.value.value }}</span>
                    <span class="text-sm text-gray-600 ml-1">{{ lab.value.unit }}</span>
                  </div>
                  <p v-if="lab.interpretation" class="text-sm text-gray-600 mt-1">
                    Interpretation: {{ lab.interpretation }}
                  </p>
                </div>
                <div class="text-right">
                  <p class="text-sm text-gray-500">{{ formatDate(lab.effectiveDateTime) }}</p>
                </div>
              </div>
            </div>
          </div>
        </div>

        <!-- Clinical Summary Statistics -->
        <div class="card">
          <h2 class="text-xl font-semibold text-gray-900 mb-4">Clinical Summary</h2>
          <div class="grid grid-cols-2 md:grid-cols-5 gap-4">
            <div class="text-center">
              <div class="text-2xl font-bold text-indigo-600">{{ clinicalSummary.summary.total_vaccinations }}</div>
              <div class="text-sm text-gray-600">Vaccinations</div>
            </div>
            <div class="text-center">
              <div class="text-2xl font-bold text-blue-600">{{ clinicalSummary.summary.total_conditions }}</div>
              <div class="text-sm text-gray-600">Conditions</div>
            </div>
            <div class="text-center">
              <div class="text-2xl font-bold text-green-600">{{ clinicalSummary.summary.total_medications }}</div>
              <div class="text-sm text-gray-600">Medications</div>
            </div>
            <div class="text-center">
              <div class="text-2xl font-bold text-yellow-600">{{ clinicalSummary.summary.vital_signs_count }}</div>
              <div class="text-sm text-gray-600">Vital Signs</div>
            </div>
            <div class="text-center">
              <div class="text-2xl font-bold text-purple-600">{{ clinicalSummary.summary.lab_results_count }}</div>
              <div class="text-sm text-gray-600">Lab Results</div>
            </div>
          </div>
        </div>
      </div>

      <!-- No Clinical Data Message -->
      <div v-else-if="!loading" class="card">
        <div class="text-center py-8">
          <svg class="mx-auto h-12 w-12 text-gray-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z"></path>
          </svg>
          <h3 class="mt-2 text-sm font-medium text-gray-900">No Clinical Data</h3>
          <p class="mt-1 text-sm text-gray-500">No clinical information is available for this patient.</p>
        </div>
      </div>

      <!-- IPS Bundle Sections (if available) -->
      <div v-if="ipsBundle && ipsBundle.entry" class="card">
        <h2 class="text-xl font-semibold text-gray-900 mb-4">IPS Bundle Information</h2>
        <div class="grid grid-cols-1 md:grid-cols-2 gap-4">
          <div>
            <label class="block text-sm font-medium text-gray-700">Bundle ID</label>
            <p class="mt-1 text-sm text-gray-900 font-mono">{{ ipsBundle.id }}</p>
          </div>
          <div>
            <label class="block text-sm font-medium text-gray-700">Generated</label>
            <p class="mt-1 text-sm text-gray-900">{{ formatDate(ipsBundle.timestamp) }}</p>
          </div>
          <div>
            <label class="block text-sm font-medium text-gray-700">Total Resources</label>
            <p class="mt-1 text-sm text-gray-900">{{ ipsBundle.entry ? ipsBundle.entry.length : 0 }}</p>
          </div>
          <div>
            <label class="block text-sm font-medium text-gray-700">Profile</label>
            <p class="mt-1 text-sm text-gray-900">FHIR IPS</p>
          </div>
        </div>
      </div>
    </div>

    <!-- IPS Fields Analysis -->
    <div v-if="ipsAnalysis" class="bg-white shadow rounded-lg p-6 mb-6">
      <div class="flex items-center justify-between mb-4">
        <h3 class="text-lg font-semibold text-gray-900">IPS Fields Analysis</h3>
        <div class="flex items-center space-x-2">
          <span class="text-sm text-gray-600">Completeness Score:</span>
          <span :class="[
            'px-3 py-1 rounded-full text-sm font-medium',
            ipsAnalysis.completeness_score >= 80 ? 'bg-green-100 text-green-800' :
            ipsAnalysis.completeness_score >= 60 ? 'bg-yellow-100 text-yellow-800' :
            'bg-red-100 text-red-800'
          ]">
            {{ ipsAnalysis.completeness_score }}%
          </span>
        </div>
      </div>
      
      <div class="mb-4">
        <div class="flex justify-between text-sm text-gray-600 mb-2">
          <span>{{ ipsAnalysis.filled_fields }} of {{ ipsAnalysis.total_fields }} fields completed</span>
          <span>{{ ipsAnalysis.analysis_date ? new Date(ipsAnalysis.analysis_date).toLocaleString() : '' }}</span>
        </div>
        <div class="w-full bg-gray-200 rounded-full h-2">
          <div 
            :class="[
              'h-2 rounded-full transition-all duration-300',
              ipsAnalysis.completeness_score >= 80 ? 'bg-green-500' :
              ipsAnalysis.completeness_score >= 60 ? 'bg-yellow-500' :
              'bg-red-500'
            ]"
            :style="{ width: ipsAnalysis.completeness_score + '%' }"
          ></div>
        </div>
      </div>
    </div>

    <!-- Export Modal -->
    <div v-if="showExportModal" class="fixed inset-0 bg-gray-600 bg-opacity-50 overflow-y-auto h-full w-full z-50">
      <div class="relative top-20 mx-auto p-5 border w-96 shadow-lg rounded-md bg-white">
        <div class="mt-3">
          <h3 class="text-lg font-medium text-gray-900 mb-4">Export to FHIR Server</h3>
          
          <div class="mb-4">
            <label for="target-server" class="block text-sm font-medium text-gray-700 mb-2">
              Target FHIR Server URL
            </label>
            <input
              id="target-server"
              v-model="targetServer"
              type="url"
              placeholder="https://example.com/fhir"
              class="input-field"
            />
          </div>
          
          <div class="flex justify-end space-x-3">
            <button @click="showExportModal = false" class="btn-secondary">
              Cancel
            </button>
            <button @click="exportToFHIR" class="btn-primary" :disabled="!targetServer || exporting">
              {{ exporting ? 'Exporting...' : 'Export' }}
            </button>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
import { patientService } from '../services/api'

export default {
  name: 'PatientPassport',
  props: {
    id: {
      type: String,
      required: true
    }
  },
  data() {
    return {
      patientId: this.id,
      patient: null,
      clinicalSummary: null,
      ipsBundle: null,
      ipsAnalysis: null,
      loading: true,
      syncing: false,
      error: null,
      showExportModal: false,
      targetServer: '',
      exporting: false
    }
  },
  computed: {
    patientName() {
      if (this.patient && this.patient.name) {
        return this.patient.name
      }
      return null
    },
    
    patientGender() {
      if (this.patient && this.patient.gender) {
        return this.patient.gender
      }
      return null
    },
    
    patientBirthDate() {
      if (this.patient && this.patient.birthDate) {
        return this.patient.birthDate
      }
      return null
    }
  },
  methods: {
    async syncFromFHIR() {
      this.syncing = true
      try {
        // Call the sync endpoint
        await patientService.syncFHIR()
        
        // Reload the clinical data
        this.clinicalSummary = await patientService.getPatientClinicalSummary(this.patientId)
        
        // Show success message
        console.log("Successfully synced from OpenMRS FHIR")
      } catch (error) {
        console.error("Error syncing from FHIR:", error)
        this.error = "Sync failed. Please check backend/FHIR connectivity."
      } finally {
        this.syncing = false
      }
    },

    
    async loadPatientPassport() {
      this.loading = true
      this.error = null
      
      try {
        // Load basic patient data
        this.patient = await patientService.getPatient(this.patientId)
        
        // Load clinical summary
        try {
          this.clinicalSummary = await patientService.getPatientClinicalSummary(this.patientId)
        } catch (clinicalError) {
          console.warn('Clinical data not available:', clinicalError)
          this.clinicalSummary = null
        }
        
        // Try to load IPS bundle (optional)
        try {
          this.ipsBundle = await patientService.getIPSBundle(this.patientId)
        } catch (ipsError) {
          console.warn('IPS bundle not available:', ipsError)
          this.ipsBundle = null
        }
        
      } catch (error) {
        this.error = 'Failed to load patient passport. Please check if the patient exists.'
        console.error('Error loading patient passport:', error)
      } finally {
        this.loading = false
      }
    },

    async downloadJSON() {
      try {
        const data = {
          patient: this.patient,
          clinicalSummary: this.clinicalSummary,
          ipsBundle: this.ipsBundle,
          timestamp: new Date().toISOString()
        }
        
        const blob = new Blob([JSON.stringify(data, null, 2)], {
          type: 'application/json'
        })
        const url = window.URL.createObjectURL(blob)
        const a = document.createElement('a')
        a.href = url
        a.download = `patient_passport_${this.patientId}.json`
        document.body.appendChild(a)
        a.click()
        window.URL.revokeObjectURL(url)
        document.body.removeChild(a)
      } catch (error) {
        console.error('Error downloading JSON:', error)
      }
    },

    async downloadPDF() {
      try {
        const blob = await patientService.downloadPDF(this.patientId)
        const url = window.URL.createObjectURL(blob)
        const a = document.createElement('a')
        a.href = url
        a.download = `patient_passport_${this.patientId}.pdf`
        document.body.appendChild(a)
        a.click()
        window.URL.revokeObjectURL(url)
        document.body.removeChild(a)
      } catch (error) {
        console.error('Error downloading PDF:', error)
        this.error = 'Failed to download PDF. Please try again.'
      }
    },

    async exportToFHIR() {
      if (!this.targetServer) return
      
      this.exporting = true
      try {
        const result = await patientService.exportToFHIRServer(this.patientId, this.targetServer)
        alert(`Successfully exported to ${this.targetServer}`)
        this.showExportModal = false
        this.targetServer = ''
      } catch (error) {
        console.error('Error exporting to FHIR server:', error)
        alert(`Failed to export: ${error.response?.data?.error || error.message}`)
      } finally {
        this.exporting = false
      }
    },

    async analyzeIPSFields() {
      try {
        this.loading = true
        this.ipsAnalysis = await patientService.analyzeIPSFields(this.patientId)
        if (window.$toast) {
          window.$toast({
            message: `IPS analysis completed. Completeness: ${this.ipsAnalysis.completeness_score}%`,
            type: 'success'
          })
        }
      } catch (error) {
        console.error('Error analyzing IPS fields:', error)
        if (window.$toast) {
          window.$toast({
            message: 'Failed to analyze IPS fields',
            type: 'error'
          })
        }
      } finally {
        this.loading = false
      }
    },

    formatDate(dateString) {
      if (!dateString) return 'Unknown'
      return new Date(dateString).toLocaleDateString()
    }
  },

  mounted() {
    this.loadPatientPassport()
  }
}
</script>
