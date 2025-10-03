import axios from 'axios'

const API_BASE_URL = process.env.VUE_APP_API_URL || 'http://localhost:5001/api'

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json'
  }
})

export const patientService = {
  // Get list of all patients
  async getPatients() {
    try {
      const response = await api.get('/patients')
      return response.data
    } catch (error) {
      console.error('Error fetching patients:', error)
      throw error
    }
  },

  // Get a specific patient by ID
  async getPatient(patientId) {
    try {
      const response = await api.get(`/patients/${patientId}`)
      return response.data
    } catch (error) {
      console.error('Error fetching patient:', error)
      throw error
    }
  },

  // Get patient vaccinations - From backend immunization endpoint
  async getPatientVaccinations(patientId) {
    try {
      const response = await api.get(`/patients/${patientId}/immunizations`)
      const data = response.data
      
      const vaccinations = []
      for (const imm of data || []) {
        const vaccination = {
          id: imm.id || `vaccination-${Math.random()}`,
          vaccineType: imm.vaccineCode || 'Unknown',
          status: imm.status || 'completed',
          effectiveDateTime: imm.occurrenceDateTime || imm.effectiveDateTime,
          immunizationDate: imm.occurrenceDateTime || imm.effectiveDateTime,
          lotNumber: imm.lotNumber,
          expirationDate: imm.expirationDate
        }
        vaccinations.push(vaccination)
      }
      
      return vaccinations
    } catch (error) {
      console.error('Error fetching patient vaccinations:', error)
      // Return empty array instead of throwing
      return []
    }
  },

  // Get patient conditions - From our backend clinical data endpoint
  async getPatientConditions(patientId) {
    try {
      const response = await api.get(`/patients/${patientId}/clinical-data`)
      const data = response.data
      
      const conditions = []
      for (const condition of data.conditions || []) {
        const cond = {
          id: condition.id || `condition-${Math.random()}`,
          code: condition.display || 'Unknown', // Vue expects 'code' field to display
          display: condition.display || 'Unknown',
          clinicalStatus: condition.status || 'Unknown',
          verificationStatus: 'confirmed', // Default value
          category: 'encounter-diagnosis', // Default value
          onsetDateTime: condition.recordedDate || new Date().toISOString(),
          recordedDate: condition.recordedDate || new Date().toISOString()
        }
        conditions.push(cond)
      }
      
      return conditions
    } catch (error) {
      console.error('Error fetching patient conditions:', error)
      // Return empty array instead of throwing
      return []
    }
  },

  // Get patient medications - From our backend clinical data endpoint
  async getPatientMedications(patientId) {
    try {
      const response = await api.get(`/patients/${patientId}/clinical-data`)
      const data = response.data
      
      const medications = []
      for (const medication of data.medications || []) {
        const med = {
          id: medication.id || `medication-${Math.random()}`,
          medication: medication.name || 'Unknown', // Vue expects 'medication' field
          name: medication.name || 'Unknown',
          status: medication.status || 'active',
          intent: 'order', // Default value
          authoredOn: new Date().toISOString(), // Default value
          dosageInstruction: [{
            text: `Take ${medication.quantity || 'as prescribed'}`,
            timing: {},
            dose: {
              value: 1,
              unit: 'dose'
            }
          }]
        }
        medications.push(med)
      }
      
      return medications
    } catch (error) {
      console.error('Error fetching patient medications:', error)
      // Return empty array instead of throwing
      return []
    }
  },

  // Get patient observations (vital signs, lab results) - Mock data for now
  async getPatientObservations(patientId) {
    try {
      // Return empty array for now since we don't have observations in our backend
      return []
    } catch (error) {
      console.error('Error fetching patient observations:', error)
      return []
    }
  },

  // Get comprehensive clinical summary - Use our backend endpoint
  async getPatientClinicalSummary(patientId) {
    try {
      const response = await api.get(`/patients/${patientId}/clinical-data`)
      const data = response.data
      
      // Transform our backend data to match what Vue component expects
      const clinicalSummary = {
        patient_id: patientId,
        vital_signs: [], // Empty for now
        lab_results: [], // Empty for now
        vaccinations: [], // Empty for now
        conditions: (data.conditions || []).map(condition => ({
          id: condition.id || `condition-${Math.random()}`,
          code: condition.display || 'Unknown', // Vue expects 'code' field
          display: condition.display || 'Unknown',
          clinicalStatus: condition.status || 'active',
          verificationStatus: 'confirmed',
          category: 'encounter-diagnosis',
          onsetDateTime: condition.recordedDate || new Date().toISOString(),
          recordedDate: condition.recordedDate || new Date().toISOString()
        })),
        medications: (data.medications || []).map(medication => ({
          id: medication.id || `medication-${Math.random()}`,
          medication: medication.name || 'Unknown', // Vue expects 'medication' field
          name: medication.name || 'Unknown',
          status: medication.status || 'active',
          intent: 'order',
          authoredOn: new Date().toISOString(),
          dosageInstruction: [{
            text: `Take ${medication.quantity || 'as prescribed'}`,
            timing: {},
            dose: {
              value: 1,
              unit: 'dose'
            }
          }]
        })),
        summary: {
          total_observations: 0,
          total_conditions: data.conditions ? data.conditions.length : 0,
          total_medications: data.medications ? data.medications.length : 0,
          total_vaccinations: 0,
          vital_signs_count: 0,
          lab_results_count: 0
        }
      }
      
      return clinicalSummary
    } catch (error) {
      console.error('Error fetching patient clinical summary:', error)
      throw error
    }
  },

  // Trigger backend sync from HAPI FHIR
  async syncFromFHIR() {
    try {
      const response = await api.post('/sync')
      return response.data
    } catch (error) {
      console.error('Error syncing from FHIR:', error)
      throw error
    }
  },

  // Create a new Patient via backend → HAPI FHIR
  async createPatient({ name, gender, birthDate }) {
    try {
      const response = await api.post('/patients', { name, gender, birthDate })
      return response.data
    } catch (error) {
      console.error('Error creating patient:', error)
      throw error
    }
  },

  // Get IPS bundle for a patient
  async getIPSBundle(patientId) {
    try {
      const response = await api.get(`/ips/${patientId}`)
      return response.data
    } catch (error) {
      console.error('Error fetching IPS bundle:', error)
      throw error
    }
  },

  // Download PDF passport
  async downloadPDF(patientId) {
    try {
      const response = await api.get(`/ips/${patientId}?format=pdf`, {
        responseType: 'blob'
      })
      return response.data
    } catch (error) {
      console.error('Error downloading PDF:', error)
      throw error
    }
  },

  // Export IPS bundle to another FHIR server
  async exportToFHIRServer(patientId, targetServer) {
    try {
      const response = await api.post(`/ips/${patientId}/export`, {
        targetServer: targetServer
      })
      return response.data
    } catch (error) {
      console.error('Error exporting to FHIR server:', error)
      throw error
    }
  },

  // Analyze IPS fields completeness
  async analyzeIPSFields(patientId) {
    try {
      const response = await api.get(`/ips/${patientId}/analysis`)
      return response.data
    } catch (error) {
      console.error('Error analyzing IPS fields:', error)
      throw error
    }
  }
}

export default api



