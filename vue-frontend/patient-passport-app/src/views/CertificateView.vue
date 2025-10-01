<template>
  <div class="px-4 py-6 sm:px-0">
    <!-- Header -->
    <div class="text-center mb-8">
      <h1 class="text-4xl font-bold text-gray-900 mb-4">
        Certificate Details
      </h1>
      <p class="text-xl text-gray-600">
        View digital health certificate information
      </p>
    </div>

    <!-- Certificate Information -->
    <div v-if="certificate" class="max-w-4xl mx-auto">
      <div class="card mb-6">
        <h3 class="text-xl font-semibold text-gray-900 mb-4">
          Certificate Information
        </h3>
        
        <div class="grid grid-cols-1 md:grid-cols-2 gap-6">
          <div>
            <h4 class="font-medium text-gray-900 mb-2">Patient Information</h4>
            <div class="space-y-1 text-sm text-gray-600">
              <p><strong>Name:</strong> {{ certificate.patient?.name || 'N/A' }}</p>
              <p><strong>ID:</strong> {{ certificate.patient?.id || 'N/A' }}</p>
              <p><strong>Birth Date:</strong> {{ certificate.patient?.birthDate || 'N/A' }}</p>
              <p><strong>Gender:</strong> {{ certificate.patient?.gender || 'N/A' }}</p>
              <p v-if="certificate.patient?.address"><strong>📍 Address:</strong> {{ certificate.patient.address }}</p>
              <p v-if="certificate.patient?.phone"><strong>📞 Phone:</strong> {{ certificate.patient.phone }}</p>
            </div>
          </div>
          
          <div>
            <h4 class="font-medium text-gray-900 mb-2">Certificate Details</h4>
            <div class="space-y-1 text-sm text-gray-600">
              <p><strong>Purpose:</strong> {{ certificate.purpose || 'N/A' }}</p>
              <p><strong>Status:</strong> 
                <span :class="certificate.status === 'valid' ? 'text-green-600' : 'text-red-600'">
                  {{ certificate.status || 'N/A' }}
                </span>
              </p>
              <p><strong>Issued:</strong> {{ formatDateTime(certificate.issued_at) }}</p>
              <p><strong>Expires:</strong> {{ formatDateTime(certificate.expires_at) }}</p>
            </div>
          </div>
        </div>
        
        <div class="mt-6">
          <h4 class="font-medium text-gray-900 mb-2">📋 Health Data Synchronized from OpenMRS</h4>
          <div class="grid grid-cols-1 md:grid-cols-2 gap-4">
            <div>
              <h5 class="text-sm font-medium text-gray-700 mb-2">✅ Demographics Data</h5>
              <div class="space-y-1">
                <div v-for="(value, field) in certificate.health_data?.demographics || {}" :key="field" 
                     class="flex items-center text-sm">
                  <span v-if="value" class="text-green-600 mr-2">✓</span>
                  <span v-else class="text-gray-400 mr-2">○</span>
                  <span :class="value ? 'text-gray-900' : 'text-gray-500'">
                    {{ field }}
                  </span>
                </div>
              </div>
            </div>
            <div>
              <h5 class="text-sm font-medium text-gray-700 mb-2">🏥 Clinical Data</h5>
              <div v-if="Object.keys(certificate.health_data?.clinical || {}).length > 0" class="space-y-1">
                <div v-for="(value, section) in certificate.health_data?.clinical || {}" :key="section" 
                     class="flex items-center text-sm">
                  <span v-if="value" class="text-green-600 mr-2">✓</span>
                  <span v-else class="text-gray-400 mr-2">○</span>
                  <span :class="value ? 'text-gray-900' : 'text-gray-500'">
                    {{ section }}
                  </span>
                </div>
              </div>
              <div v-else class="text-sm text-gray-500 italic">
                No clinical data available
              </div>
            </div>
          </div>
        </div>
        
        <div class="mt-6 p-4 bg-blue-50 rounded-md">
          <p class="text-sm text-blue-800">
            <strong>IPS Completeness Score:</strong> {{ certificate.metadata?.ips_completeness_score || 0 }}%
          </p>
        </div>
      </div>

      <!-- Actions -->
      <div class="card">
        <h3 class="text-xl font-semibold text-gray-900 mb-4">
          Certificate Actions
        </h3>
        
        <div class="flex space-x-4">
          <button 
            @click="generateQRCode"
            class="btn-primary"
            :disabled="loading"
          >
            <svg class="w-5 h-5 mr-2 inline" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 4v1m6 11h2m-6 0h-2v4m0-11v3m0 0h.01M12 12h4.01M16 20h4M4 12h4m12 0a9 9 0 11-18 0 9 9 0 0118 0z"></path>
            </svg>
            Generate QR Code
          </button>
          
          <button 
            @click="goBack"
            class="btn-secondary"
          >
            <svg class="w-5 h-5 mr-2 inline" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M10 19l-7-7m0 0l7-7m-7 7h18"></path>
            </svg>
            Back to Wallet
          </button>
        </div>
      </div>
    </div>

    <!-- Loading State -->
    <div v-if="loading" class="text-center py-8">
      <div class="inline-block animate-spin rounded-full h-8 w-8 border-b-2 border-primary-600"></div>
      <span class="ml-2 text-gray-600">Loading certificate...</span>
    </div>

    <!-- Error State -->
    <div v-if="error" class="bg-red-50 border border-red-200 rounded-md p-4 mb-4">
      <p class="text-red-800">{{ error }}</p>
    </div>
  </div>
</template>

<script>
import { certificateService } from '../services/api'

export default {
  name: 'CertificateView',
  props: {
    id: {
      type: String,
      required: true
    }
  },
  data() {
    return {
      certificate: null,
      loading: false,
      error: null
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
    
    async loadCertificate() {
      this.loading = true
      this.error = null
      
      try {
        this.certificate = await certificateService.getCertificate(this.id)
      } catch (error) {
        this.error = 'Failed to load certificate'
        console.error('Error loading certificate:', error)
      } finally {
        this.loading = false
      }
    },
    
    async generateQRCode() {
      try {
        const qrData = await certificateService.generateQRCode(this.id)
        if (window.$toast) {
          window.$toast({ 
            message: 'QR code generated successfully',
            type: 'success'
          })
        }
        // In a real app, you would display the QR code
        console.log('QR Code data:', qrData)
        // Display the QR code
        if (qrData.qr_code_data) {
          // Create QR code image element
          const qrImg = document.createElement("img");
          qrImg.src = `data:image/png;base64,${qrData.qr_code_data}`;
          qrImg.alt = "QR Code";
          qrImg.style.maxWidth = "300px";
          qrImg.style.border = "1px solid #ccc";
          qrImg.style.padding = "10px";
          qrImg.style.backgroundColor = "white";
          
          // Create modal or display area
          const modal = document.createElement("div");
          modal.style.position = "fixed";
          modal.style.top = "0";
          modal.style.left = "0";
          modal.style.width = "100%";
          modal.style.height = "100%";
          modal.style.backgroundColor = "rgba(0,0,0,0.5)";
          modal.style.display = "flex";
          modal.style.justifyContent = "center";
          modal.style.alignItems = "center";
          modal.style.zIndex = "9999";
          
          const content = document.createElement("div");
          content.style.backgroundColor = "white";
          content.style.padding = "20px";
          content.style.borderRadius = "8px";
          content.style.textAlign = "center";
          
          const title = document.createElement("h3");
          title.textContent = "Certificate QR Code";
          title.style.marginBottom = "15px";
          
          const closeBtn = document.createElement("button");
          closeBtn.textContent = "Close";
          closeBtn.style.marginTop = "15px";
          closeBtn.style.padding = "8px 16px";
          closeBtn.style.backgroundColor = "#007bff";
          closeBtn.style.color = "white";
          closeBtn.style.border = "none";
          closeBtn.style.borderRadius = "4px";
          closeBtn.style.cursor = "pointer";
          
          closeBtn.onclick = () => document.body.removeChild(modal);
          
          content.appendChild(title);
          content.appendChild(qrImg);
          content.appendChild(closeBtn);
          modal.appendChild(content);
          document.body.appendChild(modal);
        }
      } catch (error) {
        console.error('Error generating QR code:', error)
        if (window.$toast) {
          window.$toast({ 
            message: 'Failed to generate QR code',
            type: 'error'
          })
        }
      }
    },
    
    goBack() {
      this.$router.push('/wallet')
    }
  },
  
  mounted() {
    this.loadCertificate()
  }
}
</script>
