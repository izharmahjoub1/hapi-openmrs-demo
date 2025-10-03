import axios from 'axios'

const API_BASE_URL = process.env.VUE_APP_DOCKER_API_URL || '/api'

const dockerApi = axios.create({
  baseURL: API_BASE_URL,
  timeout: 10000,
  headers: {
    'Content-Type': 'application/json'
  }
})

export default {
  // Network Management
  async getNetworks() {
    try {
      const response = await dockerApi.get('/networks')
      return response.data.networks || []
    } catch (error) {
      console.error('Error fetching networks:', error)
      throw new Error('Failed to fetch networks')
    }
  },

  async getNetworkDetails(networkName) {
    try {
      const response = await dockerApi.get(`/networks/${networkName}`)
      return response.data
    } catch (error) {
      console.error('Error fetching network details:', error)
      throw new Error('Failed to fetch network details')
    }
  },

  // Container Management
  async getContainers() {
    try {
      const response = await dockerApi.get('/containers')
      return response.data.containers || []
    } catch (error) {
      console.error('Error fetching containers:', error)
      throw new Error('Failed to fetch containers')
    }
  },

  async getContainerDetails(containerId) {
    try {
      const response = await dockerApi.get(`/containers/${containerId}`)
      return response.data
    } catch (error) {
      console.error('Error fetching container details:', error)
      throw new Error('Failed to fetch container details')
    }
  },

  async restartContainer(containerId) {
    try {
      const response = await dockerApi.post(`/containers/${containerId}/restart`)
      return response.data
    } catch (error) {
      console.error('Error restarting container:', error)
      throw new Error('Failed to restart container')
    }
  },

  async stopContainer(containerId) {
    try {
      const response = await dockerApi.post(`/containers/${containerId}/stop`)
      return response.data
    } catch (error) {
      console.error('Error stopping container:', error)
      throw new Error('Failed to stop container')
    }
  },

  async startContainer(containerId) {
    try {
      const response = await dockerApi.post(`/containers/${containerId}/start`)
      return response.data
    } catch (error) {
      console.error('Error starting container:', error)
      throw new Error('Failed to start container')
    }
  },

  async updateContainerConfig(containerId, config) {
    try {
      const response = await dockerApi.put(`/containers/${containerId}/config`, config)
      return response.data
    } catch (error) {
      console.error('Error updating container config:', error)
      throw new Error('Failed to update container configuration')
    }
  },

  // Container Logs
  async getContainerLogs(containerId, lines = 100) {
    try {
      const response = await dockerApi.get(`/containers/${containerId}/logs?lines=${lines}`)
      return response.data.logs || []
    } catch (error) {
      console.error('Error fetching container logs:', error)
      throw new Error('Failed to fetch container logs')
    }
  },

  // Health Checks
  async getContainerHealth(containerId) {
    try {
      const response = await dockerApi.get(`/containers/${containerId}/health`)
      return response.data
    } catch (error) {
      console.error('Error fetching container health:', error)
      throw new Error('Failed to fetch container health')
    }
  },

  // System Information
  async getSystemInfo() {
    try {
      const response = await dockerApi.get('/system/info')
      return response.data
    } catch (error) {
      console.error('Error fetching system info:', error)
      throw new Error('Failed to fetch system information')
    }
  },

  // Configuration Management
  async getConfiguration() {
    try {
      const response = await dockerApi.get('/configuration')
      return response.data
    } catch (error) {
      console.error('Error fetching configuration:', error)
      throw new Error('Failed to fetch configuration')
    }
  },

  async updateConfiguration(config) {
    try {
      const response = await dockerApi.put('/configuration', config)
      return response.data
    } catch (error) {
      console.error('Error updating configuration:', error)
      throw new Error('Failed to update configuration')
    }
  },

  // Network Operations
  async connectContainerToNetwork(containerId, networkName) {
    try {
      const response = await dockerApi.post(`/containers/${containerId}/networks/${networkName}/connect`)
      return response.data
    } catch (error) {
      console.error('Error connecting container to network:', error)
      throw new Error('Failed to connect container to network')
    }
  },

  async disconnectContainerFromNetwork(containerId, networkName) {
    try {
      const response = await dockerApi.post(`/containers/${containerId}/networks/${networkName}/disconnect`)
      return response.data
    } catch (error) {
      console.error('Error disconnecting container from network:', error)
      throw new Error('Failed to disconnect container from network')
    }
  },

  // Port Management
  async updateContainerPorts(containerId, portMappings) {
    try {
      const response = await dockerApi.put(`/containers/${containerId}/ports`, { ports: portMappings })
      return response.data
    } catch (error) {
      console.error('Error updating container ports:', error)
      throw new Error('Failed to update container ports')
    }
  },

  // Environment Variables
  async updateContainerEnvVars(containerId, envVars) {
    try {
      const response = await dockerApi.put(`/containers/${containerId}/env`, { environment: envVars })
      return response.data
    } catch (error) {
      console.error('Error updating container environment variables:', error)
      throw new Error('Failed to update container environment variables')
    }
  },

  // Bulk Operations
  async restartAllContainersInNetwork(networkName) {
    try {
      const response = await dockerApi.post(`/networks/${networkName}/restart-all`)
      return response.data
    } catch (error) {
      console.error('Error restarting all containers in network:', error)
      throw new Error('Failed to restart all containers in network')
    }
  },

  async stopAllContainersInNetwork(networkName) {
    try {
      const response = await dockerApi.post(`/networks/${networkName}/stop-all`)
      return response.data
    } catch (error) {
      console.error('Error stopping all containers in network:', error)
      throw new Error('Failed to stop all containers in network')
    }
  }
}
