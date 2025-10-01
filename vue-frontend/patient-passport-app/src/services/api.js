import axios from 'axios'

const API_BASE_URL = 'http://localhost:5005/api'
const FHIR_BASE_URL = 'http://localhost:5005/api'

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json'
  }
})

const fhirApi = axios.create({
  baseURL: FHIR_BASE_URL,
  headers: {
    'Content-Type': 'application/json'
  }
})

export const patientService = {
  async getPatients() {
    try {
      const response = await api.get('/patients')
      return response.data
    } catch (error) {
      console.error('Error fetching patients:', error)
      throw error
    }
  },

  async getPatient(id) {
    try {
      const response = await api.get(`/patients/${id}`)
      return response.data
    } catch (error) {
      console.error('Error fetching patient:', error)
      throw error
    }
  },

  async getPatientClinicalSummary(id) {
    try {
      const response = await api.get(`/patients/${id}/clinical-data`)
      return response.data
    } catch (error) {
      console.error('Error fetching clinical summary:', error)
      throw error
    }
  },

  async getPatientObservations(id) {
    try {
      const response = await fhirApi.get(`/Observation?patient=${id}`)
      return response.data
    } catch (error) {
      console.error('Error fetching observations:', error)
      throw error
    }
  },

  async getPatientConditions(id) {
    try {
      const response = await fhirApi.get(`/Condition?patient=${id}`)
      return response.data
    } catch (error) {
      console.error('Error fetching conditions:', error)
      throw error
    }
  },

  async getPatientMedications(id) {
    try {
      const response = await fhirApi.get(`/MedicationStatement?patient=${id}`)
      return response.data
    } catch (error) {
      console.error('Error fetching medications:', error)
      throw error
    }
  },

  async getPatientImmunizations(id) {
    try {
      const response = await api.get(`/patients/${id}/immunizations`)
      return response.data
    } catch (error) {
      console.error('Error fetching immunizations:', error)
      throw error
    }
  },

  async syncFHIR() {
    try {
      const response = await api.post('/sync')
      return response.data
    } catch (error) {
      console.error('Error syncing FHIR:', error)
      throw error
    }
  },

  async analyzeIPSFields(patientId) {
    try {
      const response = await api.get(`/patients/${patientId}/ips-analysis`)
      return response.data
    } catch (error) {
      console.error("Error analyzing IPS fields:", error)
      throw error
    }
  },

  async shareCertificate(certificateId, sharingData) {
    try {
      const response = await api.post(`/certificates/share/${certificateId}`, sharingData)
      return response.data
    } catch (error) {
      console.error("Error sharing certificate:", error)
      throw error
    }
  }
}

export const certificateService = {
  async requestCertificate(requestData) {
    try {
      const response = await api.post('/certificates/request', requestData)
      return response.data
    } catch (error) {
      console.error("Error requesting certificate:", error)
      throw error
    }
  },

  async prepareHajjCertificate(patientId, purpose) {
    try {
      const response = await api.post('/certificates/hajj', {
        patientId,
        purpose
      })
      return response.data
    } catch (error) {
      console.error("Error preparing Hajj certificate:", error)
      throw error
    }
  },

  async getStoredCertificates(patientId) {
    try {
      const response = await api.get(`/certificates/stored/${patientId}`)
      return response.data
    } catch (error) {
      console.error("Error fetching stored certificates:", error)
      throw error
    }
  },

  async getCertificate(certificateId) {
    try {
      const response = await api.get(`/certificates/details/${certificateId}`)
      return response.data
    } catch (error) {
      console.error("Error fetching certificate details:", error)
      throw error
    }
  },

  async generateQRCode(certificateId) {
    try {
      const response = await api.get(`/certificates/qr/${certificateId}`)
      return response.data
    } catch (error) {
      console.error("Error generating QR code:", error)
      throw error
    }
  },

  async syncIPSMultiProvider(identifierSystem, identifierValue) {
    try {
      const response = await api.post('/sync/multi-provider', {
        identifierSystem,
        identifierValue
      })
      return response.data
    } catch (error) {
      console.error("Error syncing IPS from multiple providers:", error)
      throw error
    }
  }
}