<template>
  <div class="px-4 py-6 sm:px-0">
    <!-- Header -->
    <div class="text-center mb-8">
      <h1 class="text-4xl font-bold text-gray-900 mb-4">
        Digital Health Wallet
      </h1>
      <p class="text-xl text-gray-600 mb-8">
        Manage your health certificates and control data disclosure
      </p>
    </div>

    <!-- Patient Selection -->
    <div class="max-w-4xl mx-auto mb-8">
      <div class="card">
        <h2 class="text-2xl font-semibold text-gray-900 mb-4">
          Select Your Health Profile
        </h2>
        
        <div class="mb-4">
          <input
            v-model="searchQuery"
            type="text"
            placeholder="Search for your patient record..."
            class="input-field"
            @input="searchPatients"
          />
        </div>

        <!-- Patient List -->
        <div v-if="filteredPatients.length > 0" class="space-y-2 mb-6">
          <div
            v-for="patient in filteredPatients"
            :key="patient.id"
            class="border border-gray-200 rounded-lg p-4 hover:bg-gray-50 cursor-pointer transition-colors"
            :class="{ 'border-blue-500 bg-blue-50': selectedPatient?.id === patient.id }"
            @click="selectPatient(patient)"
          >
            <div class="flex justify-between items-start">
              <div>
                <h4 class="font-medium text-gray-900">{{ patient.name }}</h4>
                <p class="text-sm text-gray-600">
                  ID: {{ patient.id }} | {{ patient.gender }} | {{ patient.birthDate || 'Birth date unknown' }}
                </p>
                <div v-if="patient.address || patient.phone" class="mt-2">
                  <p v-if="patient.address" class="text-xs text-gray-500">
                    📍 {{ formatAddress(patient.address) }}
                  </p>
                  <p v-if="patient.phone" class="text-xs text-gray-500">
                    📞 {{ patient.phone }}
                  </p>
                </div>
              </div>
              <div class="flex items-center space-x-2">
                <span v-if="selectedPatient?.id === patient.id" class="text-blue-600 text-sm font-medium">
                  Selected
                </span>
                <button class="btn-primary text-sm">
                  Select Profile
                </button>
              </div>
            </div>
          </div>
        </div>

        <!-- Load Patients Button -->
        <div v-if="!loading && filteredPatients.length === 0" class="text-center">
          <button @click="loadAllPatients" class="btn-primary">
            Load All Patients
          </button>
        </div>
      </div>
    </div>

    <!-- Certificate Management -->
    <div v-if="selectedPatient" class="max-w-4xl mx-auto">
      <!-- Patient Info -->
      <div class="card mb-6">
        <h3 class="text-xl font-semibold text-gray-900 mb-4">
          Selected Patient: {{ selectedPatient.name }}
        </h3>
        <div class="grid grid-cols-1 md:grid-cols-3 gap-4 text-sm">
          <div>
            <span class="font-medium text-gray-700">Patient ID:</span>
            <span class="text-gray-900">{{ selectedPatient.id }}</span>
          </div>
          <div>
            <span class="font-medium text-gray-700">Gender:</span>
            <span class="text-gray-900">{{ selectedPatient.gender }}</span>
          </div>
          <div>
            <span class="font-medium text-gray-700">Birth Date:</span>
            <span class="text-gray-900">{{ selectedPatient.birthDate || 'Unknown' }}</span>
          </div>
        </div>
        <div v-if="selectedPatient.address || selectedPatient.phone" class="mt-4 pt-4 border-t">
          <div v-if="selectedPatient.address" class="text-sm">
            <span class="font-medium text-gray-700">📍 Address:</span>
            <span class="text-gray-900">{{ formatAddress(selectedPatient.address) }}</span>
          </div>
          <div v-if="selectedPatient.phone" class="text-sm mt-1">
            <span class="font-medium text-gray-700">📞 Phone:</span>
            <span class="text-gray-900">{{ selectedPatient.phone }}</span>
          </div>
        </div>
      </div>

      <!-- Existing Certificates -->
      <div v-if="storedCertificates.length > 0" class="card mb-6">
        <h3 class="text-xl font-semibold text-gray-900 mb-4">
          🏆 Your Existing Health Certificates
        </h3>
        <p class="text-gray-600 mb-4">
          You have {{ storedCertificates.length }} certificate(s) ready for sharing:
        </p>
        
        <div class="space-y-4">
          <div 
            v-for="cert in storedCertificates" 
            :key="cert.id"
            class="border border-gray-200 rounded-lg p-4 bg-gray-50"
          >
            <div class="flex justify-between items-start">
              <div class="flex-1">
                <div class="flex items-center space-x-2 mb-2">
                  <h4 class="font-medium text-gray-900">{{ cert.purpose }}</h4>
                  <span :class="[
                    'px-2 py-1 rounded-full text-xs font-medium',
                    cert.status === 'valid' ? 'bg-green-100 text-green-800' : 'bg-red-100 text-red-800'
                  ]">
                    {{ cert.status }}
                  </span>
                </div>
                <div class="text-sm text-gray-600 space-y-1">
                  <p><strong>Certificate ID:</strong> {{ cert.id }}</p>
                  <p><strong>Issued:</strong> {{ formatDateTime(cert.issued_at) }}</p>
                  <p><strong>Expires:</strong> {{ formatDateTime(cert.expires_at) }}</p>
                </div>
              </div>
              <div class="flex space-x-2 ml-4">
                <button 
                  @click="viewCertificate(cert)"
                  class="btn-secondary text-sm"
                >
                  View Details
                </button>
                <button 
                  @click="shareCertificate(cert)"
                  class="btn-primary text-sm"
                  :disabled="cert.status !== 'approved'"
                >
                  🕋 Share QR Code
                </button>
              </div>
            </div>
          </div>
        </div>
      </div>

      <!-- No Certificates Message -->
      <div v-else class="card mb-6">
        <h3 class="text-xl font-semibold text-gray-900 mb-4">
          📋 No Certificates Yet
        </h3>
        <p class="text-gray-600 mb-4">
          You don't have any health certificates yet. Create your first certificate below.
        </p>
      </div>

      <!-- Data Selection -->
      <div class="card mb-6">
        <h3 class="text-xl font-semibold text-gray-900 mb-4">
          Select Health Data to Include in Certificate
        </h3>
        
        <!-- IPS Analysis -->
        <div v-if="ipsAnalysis" class="mb-6">
          <div class="flex items-center justify-between mb-4">
            <h4 class="text-lg font-medium text-gray-800">Health Data Completeness</h4>
            <div class="flex items-center space-x-2">
              <span class="text-sm text-gray-600">Score:</span>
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

          <!-- Data Categories -->
          <div class="grid grid-cols-1 md:grid-cols-2 gap-4">
            <!-- Demographics -->
            <div class="border rounded-lg p-4">
              <h5 class="font-medium text-gray-900 mb-3">Demographics</h5>
              <div class="space-y-2">
                <label v-for="(field, fieldName) in ipsAnalysis.sections['Patient Demographics'].fields" 
                       :key="fieldName" class="flex items-center space-x-2">
                  <input 
                    type="checkbox" 
                    :checked="field.filled && selectedData.demographics[fieldName]"
                    :disabled="!field.filled"
                    @change="updateDataSelection('demographics', fieldName, $event.target.checked)"
                    class="rounded border-gray-300"
                  />
                  <span class="text-sm" :class="{ 'text-gray-400': !field.filled }">
                    {{ fieldName }} {{ field.required ? '*' : '' }}
                  </span>
                  <span v-if="!field.filled" class="text-xs text-gray-400">(Not available)</span>
                </label>
              </div>
            </div>

            <!-- Clinical Data -->
            <div class="border rounded-lg p-4">
              <h5 class="font-medium text-gray-900 mb-3">Clinical Data</h5>
              <div class="space-y-2">
                <label v-for="(section, sectionName) in ipsAnalysis.sections" 
                       :key="sectionName"
                       v-if="sectionName !== 'Patient Demographics'"
                       class="flex items-center space-x-2">
                  <input 
                    type="checkbox" 
                    :checked="section.has_data && selectedData.clinical[sectionName]"
                    :disabled="!section.has_data"
                    @change="updateDataSelection('clinical', sectionName, $event.target.checked)"
                    class="rounded border-gray-300"
                  />
                  <span class="text-sm" :class="{ 'text-gray-400': !section.has_data }">
                    {{ sectionName }} {{ section.required ? '*' : '' }}
                  </span>
                  <span v-if="section.has_data" class="text-xs text-gray-500">
                    ({{ section.count }} items)
                  </span>
                  <span v-else class="text-xs text-gray-400">(No data)</span>
                </label>
              </div>
            </div>
          </div>
        </div>

        <!-- Certificate Purpose -->
        <div class="mt-6">
          <label class="block text-sm font-medium text-gray-700 mb-2">
            Certificate Purpose
          </label>
          <select v-model="certificatePurpose" class="input-field">
            <option value="pilgrimage">Pilgrimage Health Certificate</option>
            <option value="travel">International Travel</option>
            <option value="emergency">Emergency Medical Care</option>
            <option value="routine">Routine Healthcare</option>
          </select>
        </div>
      </div>

      <!-- Certificate Actions -->
      <div class="card">
        <h3 class="text-xl font-semibold text-gray-900 mb-4">
          Certificate Management
        </h3>
        
        <div class="grid grid-cols-1 md:grid-cols-3 gap-4 mb-6">
          <button 
            @click="requestCertificate" 
            class="btn-primary"
            :disabled="loading || !hasSelectedData"
          >
            <svg class="w-5 h-5 mr-2 inline" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 6v6m0 0v6m0-6h6m-6 0H6"></path>
            </svg>
            Request New Certificate
          </button>
          
          <button 
            @click="syncFromAllProviders" 
            class="btn-secondary bg-green-600 hover:bg-green-700"
            :disabled="loading || !selectedPatient"
          >
            <svg class="w-5 h-5 mr-2 inline" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M4 4v5h.582m15.356 2A8.001 8.001 0 004.582 9m0 0H9m11 11v-5h-.581m0 0a8.003 8.003 0 01-15.357-2m15.357 2H15"></path>
            </svg>
            🔄 Sync from All Providers
          </button>
          
          <button 
            @click="viewStoredCertificates" 
            class="btn-secondary"
            :disabled="loading || !selectedPatient"
          >
            <svg class="w-5 h-5 mr-2 inline" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M19 11H5m14 0a2 2 0 012 2v6a2 2 0 01-2 2H5a2 2 0 01-2-2v-6a2 2 0 012-2m14 0V9a2 2 0 00-2-2M5 11V9a2 2 0 012-2m0 0V5a2 2 0 012-2h6a2 2 0 012 2v2M7 7h10"></path>
            </svg>
            View Stored Certificates
          </button>
        </div>

        <!-- Certificate Request Status -->
        <div v-if="certificateRequest" class="bg-blue-50 border border-blue-200 rounded-md p-4">
          <h4 class="font-medium text-blue-900 mb-2">Certificate Request Status</h4>
          <p class="text-blue-800 text-sm">
            Request ID: {{ certificateRequest.requestId }}<br>
            Status: {{ certificateRequest.status }}<br>
            Created: {{ formatDateTime(certificateRequest.createdAt) }}
          </p>
        </div>
      </div>

    </div>

    <!-- Loading State -->
    <div v-if="loading" class="text-center py-8">
      <div class="inline-block animate-spin rounded-full h-8 w-8 border-b-2 border-primary-600"></div>
      <span class="ml-2 text-gray-600">Loading...</span>
    </div>

    <!-- Error State -->
    <div v-if="error" class="bg-red-50 border border-red-200 rounded-md p-4 mb-4">
      <p class="text-red-800">{{ error }}</p>
    </div>

    <!-- Certificate Sharing Modal -->
    <div v-if="showSharingModal" class="fixed inset-0 bg-gray-600 bg-opacity-50 overflow-y-auto h-full w-full z-50">
      <div class="relative top-20 mx-auto p-5 border w-11/12 md:w-3/4 lg:w-1/2 shadow-lg rounded-md bg-white">
        <div class="mt-3">
          <div class="flex items-center justify-between mb-4">
            <h3 class="text-lg font-medium text-gray-900">
              🕋 Partager Certificat Hajj
            </h3>
            <button @click="closeSharingModal" class="text-gray-400 hover:text-gray-600">
              <svg class="w-6 h-6" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M6 18L18 6M6 6l12 12"></path>
              </svg>
            </button>
          </div>
          
          <div v-if="selectedCertificateForSharing" class="mb-4">
            <p class="text-sm text-gray-600 mb-2">
              Certificat: <strong>{{ selectedCertificateForSharing.purpose }}</strong><br>
              ID: <strong>{{ selectedCertificateForSharing.id }}</strong>
            </p>
          </div>

          <div v-if="sharingData" class="space-y-4">
            <!-- QR Code Display -->
            <div class="text-center">
              <h4 class="text-md font-semibold text-gray-800 mb-2">QR Code pour Vérification</h4>
              <div class="inline-block p-4 bg-white border-2 border-gray-200 rounded-lg">
                <img :src="sharingData.qr_code" alt="QR Code" class="mx-auto" style="max-width: 200px;">
              </div>
              <p class="text-xs text-gray-500 mt-2">
                Scannez ce QR code pour vérifier le certificat
              </p>
            </div>

            <!-- Sharing Options -->
            <div class="border-t pt-4">
              <h4 class="text-md font-semibold text-gray-800 mb-3">Options de Partage</h4>
              
              <div class="grid grid-cols-1 md:grid-cols-2 gap-3">
                <!-- Download QR Code -->
                <button @click="downloadQRCode" class="btn-primary text-sm">
                  📱 Télécharger QR Code
                </button>
                
                <!-- Copy Verification Link -->
                <button @click="copyToClipboard(sharingData.verification_url)" class="btn-secondary text-sm">
                  🔗 Copier Lien Vérification
                </button>
                
                <!-- Copy WhatsApp Text -->
                <button @click="copyToClipboard(sharingData.hajj_sharing_options.whatsapp_text)" class="btn-secondary text-sm">
                  💬 Copier pour WhatsApp
                </button>
                
                <!-- Copy SMS Text -->
                <button @click="copyToClipboard(sharingData.hajj_sharing_options.sms_text)" class="btn-secondary text-sm">
                  📱 Copier pour SMS
                </button>
              </div>
            </div>

            <!-- Hajj Context Information -->
            <div class="bg-green-50 border border-green-200 rounded-md p-3">
              <h5 class="text-sm font-semibold text-green-800 mb-2">🕋 Contexte Hajj</h5>
              <p class="text-xs text-green-700">
                Ce certificat peut être présenté aux autorités sanitaires, hôtels, 
                et établissements de transport pendant le Hajj. Le QR code permet 
                une vérification instantanée de l'authenticité.
              </p>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
import { patientService, certificateService } from '../services/api'

export default {
  name: 'DigitalHealthWallet',
  data() {
    return {
      patients: [],
      filteredPatients: [],
      searchQuery: '',
      selectedPatient: null,
      ipsAnalysis: null,
      loading: false,
      error: null,
      certificatePurpose: 'pilgrimage',
      certificateRequest: null,
      storedCertificates: [],
      showSharingModal: false,
      selectedCertificateForSharing: null,
      sharingData: null,
      selectedData: {
        demographics: {
          name: true,
          gender: true,
          birthDate: true,
          identifier: false,
          address: false,
          telecom: false,
          maritalStatus: false,
          communication: false
        },
        clinical: {}
      }
    }
  },
  computed: {
    hasSelectedData() {
      const hasDemographics = Object.values(this.selectedData.demographics).some(v => v)
      const hasClinical = Object.values(this.selectedData.clinical).some(v => v)
      return hasDemographics || hasClinical
    }
  },
  methods: {
    formatDateTime(iso) {
    },

    formatAddress(address) {
      if (!address) return "—"
      const parts = []
      if (address.street) parts.push(address.street)
      if (address.city) parts.push(address.city)
      if (address.state) parts.push(address.state)
      if (address.postalCode) parts.push(address.postalCode)
      if (address.country) parts.push(address.country)
      return parts.length > 0 ? parts.join(", ") : "—"

      if (!iso) return '—'
      try {
        const d = new Date(iso)
        return d.toLocaleString()
      } catch {
        return iso
      }
    },
    
    async loadAllPatients() {
      this.loading = true
      this.error = null
      
      try {
        this.patients = await patientService.getPatients()
        this.filteredPatients = this.patients
      } catch (error) {
        this.error = 'Failed to load patients. Please check if the backend service is running.'
        console.error('Error loading patients:', error)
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

    async selectPatient(patient) {
      this.selectedPatient = patient
      this.loading = true
      this.error = null
      
      try {
        // Try to load IPS analysis for the selected patient
        try {
          this.ipsAnalysis = await patientService.analyzeIPSFields(patient.id)
          
          // Initialize clinical data selection
          this.selectedData.clinical = {}
          for (const [sectionName, section] of Object.entries(this.ipsAnalysis.sections)) {
            if (sectionName !== 'Patient Demographics') {
              this.selectedData.clinical[sectionName] = section.has_data && section.required
            }
          }
        } catch (ipsError) {
          console.warn('IPS analysis not available, using basic patient data:', ipsError)
          // Create basic IPS analysis
          this.ipsAnalysis = {
            sections: {
              'Patient Demographics': {
                description: 'Basic patient information',
                loinc_code: '11450-4',
                count: 1,
                has_data: true,
                required: true
              }
            },
            completeness_score: 100
          }
          
          // Initialize basic clinical data selection
          this.selectedData.clinical = {}
        }
        
        // Load stored certificates for this patient
        await this.loadStoredCertificates(patient.id)
        
      } catch (error) {
        console.error('Error loading patient data:', error)
        if (window.$toast) {
          window.$toast({
            message: 'Some patient data could not be loaded, but basic information is available',
            type: 'warning'
          })
        }
      } finally {
        this.loading = false
      }
    },

    updateDataSelection(category, field, checked) {
      this.selectedData[category][field] = checked
    },

    async requestCertificate() {
      if (!this.selectedPatient || !this.hasSelectedData) {
        this.error = 'Please select a patient and at least one data field'
        return
      }

      this.loading = true
      this.error = null

      try {
        // Use enhanced Hajj certificate preparation for Hajj purpose
        if (this.certificatePurpose === 'hajj') {
          if (window.$toast) {
            window.$toast({
              message: '🕋 Preparing enhanced Hajj certificate with multi-provider data...',
              type: 'info'
            })
          }
          
          const hajjResult = await certificateService.prepareHajjCertificate(
            this.selectedPatient.id, 
            this.certificatePurpose
          )
          
          this.certificateRequest = hajjResult.certificate
          
          // Update patient data with enhanced information
          if (hajjResult.enhanced_data) {
            this.selectedPatient = {
              ...this.selectedPatient,
              ...hajjResult.enhanced_data.patient_data
            }
          }
          
          if (window.$toast) {
            window.$toast({
              message: '✅ Enhanced Hajj certificate prepared with multi-provider data',
              type: 'success'
            })
          }
          
        } else {
          // Use standard certificate request for other purposes
          const requestData = {
            patientId: this.selectedPatient.id,
            purpose: this.certificatePurpose,
            selectedData: this.selectedData,
            ipsAnalysis: this.ipsAnalysis
          }

          this.certificateRequest = await certificateService.requestCertificate(requestData)
          
          if (window.$toast) {
            window.$toast({ 
              message: 'Certificate request submitted successfully',
              type: 'success'
            })
          }
        }
        
        // Refresh stored certificates
        await this.loadStoredCertificates(this.selectedPatient.id)
        
      } catch (error) {
        this.error = 'Failed to request certificate'
        console.error('Error requesting certificate:', error)
        if (window.$toast) {
          window.$toast({ 
            message: 'Failed to request certificate',
            type: 'error'
          })
        }
      } finally {
        this.loading = false
      }
    },

    async loadStoredCertificates(patientId) {
      try {
        this.storedCertificates = await certificateService.getStoredCertificates(patientId)
      } catch (error) {
        console.error('Error loading stored certificates:', error)
        this.storedCertificates = []
      }
    },

    async viewStoredCertificates() {
      if (!this.selectedPatient) {
        window.$toast({
          message: 'Please select a patient first',
          type: 'warning'
        })
        return
      }
      
      try {
        this.loading = true
        await this.loadStoredCertificates(this.selectedPatient.id)
        
        if (this.storedCertificates.length > 0) {
          window.$toast({
            message: `Found ${this.storedCertificates.length} certificate(s) for ${this.selectedPatient.name}`,
            type: 'success'
          })
        } else {
          window.$toast({
            message: `No certificates found for ${this.selectedPatient.name}`,
            type: 'info'
          })
        }
      } catch (error) {
        console.error('Error loading stored certificates:', error)
        window.$toast({
          message: 'Error loading certificates',
          type: 'error'
        })
      } finally {
        this.loading = false
      }
    },

    viewCertificate(certificate) {
      // Navigate to certificate view
      this.$router.push(`/certificate/${certificate.id}`)
    },

    async shareCertificate(certificate) {
      try {
        // Get QR code data directly
        const qrData = await certificateService.generateQRCode(certificate.id)
        if (qrData.qr_code_data) {
          // Set up sharing data for the modal
          this.sharingData = {
            qr_code: `data:image/png;base64,${qrData.qr_code_data}`,
            verification_url: qrData.verification_url || `http://localhost:5002/verify/${certificate.id}`,
            hajj_sharing_options: {
              whatsapp_text: `🕋 Hajj Health Certificate\n\nPatient: ${this.selectedPatient.name}\nCertificate ID: ${certificate.id}\nVerify at: ${qrData.verification_url || `http://localhost:5002/verify/${certificate.id}`}`,
              sms_text: `Hajj Health Certificate - ${this.selectedPatient.name} (ID: ${certificate.id}). Verify: ${qrData.verification_url || `http://localhost:5002/verify/${certificate.id}`}`
            }
          }
          
          // Show the sharing modal
          this.showSharingModal = true
          this.selectedCertificateForSharing = certificate
          
          if (window.$toast) {
            window.$toast({ 
              message: 'QR code ready for sharing',
              type: 'success'
            })
          }
        } else {
          if (window.$toast) {
            window.$toast({ 
              message: 'QR code data not available',
              type: 'error'
            })
          }
        }
      } catch (error) {
        console.error('Error sharing certificate:', error)
        if (window.$toast) {
          window.$toast({ 
            message: 'Failed to generate sharing options',
            type: 'error'
          })
        }
      }
    },

    async syncFromAllProviders() {
      if (!this.selectedPatient) {
        window.$toast({
          message: 'Please select a patient first',
          type: 'warning'
        })
        return
      }
      
      try {
        this.loading = true
        
        // Get patient identifier for sync
        const patientId = this.selectedPatient.id
        const identifierSystem = 'http://openmrs.org/openmrs/patient'
        const identifierValue = patientId // Assuming patient ID is the identifier
        
        if (window.$toast) {
          window.$toast({
            message: '🔄 Syncing data from all healthcare providers...',
            type: 'info'
          })
        }
        
        // Perform multi-provider sync
        const syncResult = await certificateService.syncIPSMultiProvider(identifierSystem, identifierValue)
        
        // Update patient data with synced information
        this.selectedPatient = {
          ...this.selectedPatient,
          ...syncResult.patient_info
        }
        
        // Update health data selection with new data
        this.selectedData = {
          demographics: {
            name: true,
            birthDate: true,
            gender: true,
            address: true,
            phone: true
          },
          clinical: syncResult.health_data.clinical || {}
        }
        
        // Reload stored certificates
        await this.loadStoredCertificates(patientId)
        
        if (window.$toast) {
          window.$toast({
            message: `✅ Successfully synced data from ${Object.keys(syncResult.sync_status).length} providers`,
            type: 'success'
          })
        }
        
        // Log sync results for debugging
        console.log('Multi-provider sync result:', syncResult)
        
      } catch (error) {
        console.error('Error syncing from all providers:', error)
        if (window.$toast) {
          window.$toast({
            message: 'Failed to sync from all providers',
            type: 'error'
          })
        }
      } finally {
        this.loading = false
      }
    },

    copyToClipboard(text) {
      navigator.clipboard.writeText(text).then(() => {
        if (window.$toast) {
          window.$toast({ 
            message: 'Copied to clipboard',
            type: 'success'
          })
        }
      }).catch(() => {
        if (window.$toast) {
          window.$toast({ 
            message: 'Failed to copy to clipboard',
            type: 'error'
          })
        }
      })
    },

    downloadQRCode() {
      if (this.sharingData && this.sharingData.qr_code) {
        const link = document.createElement('a')
        link.href = this.sharingData.qr_code
        link.download = `hajj-certificate-${this.selectedCertificateForSharing.id}.png`
        link.click()
      }
    },

    closeSharingModal() {
      this.showSharingModal = false
      this.selectedCertificateForSharing = null
      this.sharingData = null
    }
  },

  mounted() {
    this.loadAllPatients()
  }
}
</script>
