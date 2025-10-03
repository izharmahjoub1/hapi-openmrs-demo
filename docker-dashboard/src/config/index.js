// Docker Dashboard Configuration
export default {
  // API Configuration
  api: {
    dockerApiUrl: process.env.VUE_APP_DOCKER_API_URL || 'http://localhost:3001/api',
    fhirApiUrl: process.env.VUE_APP_FHIR_API_URL || 'http://localhost:3001/api/fhir',
    timeout: 30000
  },
  
  // Application Configuration
  app: {
    title: 'Docker Networks Dashboard',
    version: '1.0.0',
    description: 'Central Configuration Dashboard for Docker Networks and FHIR Integration'
  },
  
  // Network Configuration
  networks: {
    default: ['hospital', 'ips', 'fse', 'fhir'],
    fhir: 'fhir',
    subnets: {
      hospital: '172.18.0.0/16',
      ips: '172.19.0.0/16',
      fse: '172.20.0.0/16',
      fhir: '172.22.0.0/16'
    }
  },
  
  // Auto-refresh Configuration
  refresh: {
    interval: 30000, // 30 seconds
    enabled: true
  },
  
  // Logging Configuration
  logging: {
    level: 'info',
    maxLogs: 100
  },
  
  // UI Configuration
  ui: {
    theme: 'light',
    language: 'en',
    timezone: 'UTC'
  }
}
