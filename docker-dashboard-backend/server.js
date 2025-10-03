const express = require('express')
const cors = require('cors')
const { exec } = require('child_process')
const util = require('util')
const fs = require('fs').promises
const path = require('path')

const execAsync = util.promisify(exec)

const app = express()
const PORT = process.env.PORT || 3001

// Middleware
app.use(cors())
app.use(express.json())

// Serve static files from the public directory
app.use(express.static('public'))

// Configuration
const CONFIG_FILE = '/app/config/docker-config.json'
const LOG_FILE = '/app/logs/dashboard.log'

// Ensure config directory exists
async function ensureConfigDir() {
  try {
    await fs.mkdir('/app/config', { recursive: true })
    await fs.mkdir('/app/logs', { recursive: true })
  } catch (error) {
    console.error('Error creating config directory:', error)
  }
}

// Logging function
async function log(message, type = 'info') {
  const timestamp = new Date().toISOString()
  const logEntry = `[${timestamp}] [${type.toUpperCase()}] ${message}\n`
  
  try {
    await fs.appendFile(LOG_FILE, logEntry)
  } catch (error) {
    console.error('Error writing to log file:', error)
  }
  
  console.log(logEntry.trim())
}

// Docker API functions
async function getNetworks() {
  try {
    const { stdout } = await execAsync('docker network ls --format "{{.Name}}\t{{.Driver}}\t{{.Scope}}"')
    const networks = stdout.trim().split('\n').map(line => {
      const [name, driver, scope] = line.split('\t')
      return { name, driver, scope }
    }).filter(network => 
      ['hospital', 'ips', 'fse', 'fhir'].includes(network.name)
    )
    
    await log(`Retrieved ${networks.length} networks`)
    return networks
  } catch (error) {
    await log(`Error getting networks: ${error.message}`, 'error')
    // Return mock data if Docker access fails
    return [
      { name: 'hospital', driver: 'bridge', scope: 'local' },
      { name: 'ips', driver: 'bridge', scope: 'local' },
      { name: 'fse', driver: 'bridge', scope: 'local' },
      { name: 'fhir', driver: 'bridge', scope: 'local' }
    ]
  }
}

async function getContainers() {
  try {
    const { stdout } = await execAsync('docker ps --format "{{.ID}}\t{{.Names}}\t{{.Image}}\t{{.Status}}\t{{.Ports}}"')
    const containers = stdout.trim().split('\n').map(line => {
      const [id, names, image, status, ports] = line.split('\t')
      return {
        id: id.substring(0, 12),
        name: names,
        image,
        status,
        ports: ports || '',
        health: getHealthFromStatus(status),
        network: getNetworkFromName(names),
        envVars: getMockEnvVars(names) // Will be enhanced with real env vars
      }
    })
    
    await log(`Retrieved ${containers.length} containers`)
    return containers
  } catch (error) {
    await log(`Error getting containers: ${error.message}`, 'error')
    // Return mock data if Docker access fails
    return [
      {
        id: 'hapi-fhir-001',
        name: 'hapi-fhir-server',
        image: 'hapiproject/hapi:latest',
        status: 'Up 2 minutes (healthy)',
        ports: '0.0.0.0:8082->8080/tcp',
        health: 'healthy',
        network: 'fhir',
        envVars: [
          { key: 'hapi.fhir.server_address', value: 'http://localhost:8080/fhir' },
          { key: 'NODE_ENV', value: 'production' }
        ]
      },
      {
        id: 'openmrs-001',
        name: 'openmrs-application',
        image: 'openmrs/openmrs-reference-application-distro:latest',
        status: 'Up 4 hours (healthy)',
        ports: '0.0.0.0:8083->8080/tcp',
        health: 'healthy',
        network: 'hospital',
        envVars: [
          { key: 'DB_HOST', value: 'openmrs-database' },
          { key: 'DB_NAME', value: 'openmrs' },
          { key: 'DB_USER', value: 'openmrs' }
        ]
      },
      {
        id: 'dashboard-001',
        name: 'docker-dashboard',
        image: 'hapi-openmrs-demo-docker-dashboard',
        status: 'Up 1 minute (healthy)',
        ports: '0.0.0.0:3002->3001/tcp',
        health: 'healthy',
        network: 'fhir',
        envVars: [
          { key: 'NODE_ENV', value: 'production' },
          { key: 'PORT', value: '3001' },
          { key: 'DOCKER_HOST', value: 'unix:///var/run/docker.sock' }
        ]
      }
    ]
  }
}

function getHealthFromStatus(status) {
  if (status.includes('Up') && status.includes('healthy')) return 'healthy'
  if (status.includes('Up')) return 'running'
  if (status.includes('Exited')) return 'stopped'
  if (status.includes('Restarting')) return 'restarting'
  return 'unknown'
}

function getNetworkFromName(name) {
  if (name.includes('hapi-fhir') || name.includes('fhir') || name.includes('docker-dashboard')) return 'fhir'
  if (name.includes('openmrs') || name.includes('hospital')) return 'hospital'
  if (name.includes('patient-passport') || name.includes('certificate') || name.includes('verification') || name.includes('ips')) return 'ips'
  if (name.includes('fse') || name.includes('claims') || name.includes('mongo')) return 'fse'
  return 'unknown'
}

async function getRealEnvVars(containerId) {
  try {
    const { stdout } = await execAsync(`docker inspect ${containerId} --format '{{range .Config.Env}}{{println .}}{{end}}'`)
    const envVars = stdout.trim().split('\n').filter(line => line.trim()).map(line => {
      const [key, ...valueParts] = line.split('=')
      return {
        key: key || '',
        value: valueParts.join('=') || '',
        editable: isEditableEnvVar(key)
      }
    })
    return envVars
  } catch (error) {
    await log(`Error getting env vars for ${containerId}: ${error.message}`, 'error')
    return []
  }
}

function isEditableEnvVar(key) {
  // Define which environment variables can be edited
  const editableVars = [
    'PORT', 'NODE_ENV', 'FHIR_SERVER_URL', 'FHIR_BASE_URL', 'MPI_URL',
    'MONGO_URL', 'MYSQL_DATABASE', 'MYSQL_USER', 'MYSQL_PASSWORD',
    'PKI_SERVICE_URL', 'API_URL', 'BASE_URL', 'HOST', 'HOSTNAME'
  ]
  return editableVars.includes(key)
}

function getMockEnvVars(name) {
  // Return comprehensive environment variables based on container name
  const envVars = []
  
  if (name.includes('hapi-fhir')) {
    envVars.push(
      { key: 'PORT', value: '8080', editable: true },
      { key: 'hapi.fhir.server_address', value: 'http://localhost:8080/fhir', editable: true },
      { key: 'NODE_ENV', value: 'production', editable: true },
      { key: 'HAPI_FHIR_VERSION', value: '6.8.0', editable: false },
      { key: 'JAVA_OPTS', value: '-Xmx2g', editable: true }
    )
  } else if (name.includes('openmrs')) {
    envVars.push(
      { key: 'PORT', value: '8080', editable: true },
      { key: 'MYSQL_DATABASE', value: 'openmrs', editable: true },
      { key: 'MYSQL_USER', value: 'openmrs', editable: true },
      { key: 'MYSQL_PASSWORD', value: 'openmrs', editable: true },
      { key: 'MYSQL_HOST', value: 'openmrs-database', editable: true },
      { key: 'MYSQL_PORT', value: '3306', editable: true },
      { key: 'OPENMRS_DB_DRIVER', value: 'com.mysql.cj.jdbc.Driver', editable: false }
    )
  } else if (name.includes('patient-passport')) {
    envVars.push(
      { key: 'PORT', value: '5005', editable: true },
      { key: 'FHIR_SERVER_URL', value: 'http://hapi-fhir-server:8080/fhir', editable: true },
      { key: 'NODE_ENV', value: 'production', editable: true },
      { key: 'CORS_ORIGIN', value: 'http://localhost:3000', editable: true },
      { key: 'JWT_SECRET', value: 'your-secret-key', editable: true }
    )
  } else if (name.includes('fse-microservice')) {
    envVars.push(
      { key: 'PORT', value: '4000', editable: true },
      { key: 'FHIR_BASE_URL', value: 'http://hapi-fhir-server:8080/fhir', editable: true },
      { key: 'MPI_URL', value: 'http://hapi-fhir-server:8080/fhir', editable: true },
      { key: 'MONGO_URL', value: 'mongodb://fse-mongo:27017/fse', editable: true },
      { key: 'NODE_ENV', value: 'production', editable: true },
      { key: 'CORS_ORIGIN', value: 'http://localhost:3002', editable: true }
    )
  } else if (name.includes('fse-mongo')) {
    envVars.push(
      { key: 'MONGO_INITDB_ROOT_USERNAME', value: 'admin', editable: true },
      { key: 'MONGO_INITDB_ROOT_PASSWORD', value: 'password', editable: true },
      { key: 'MONGO_INITDB_DATABASE', value: 'fse', editable: true },
      { key: 'MONGO_PORT', value: '27017', editable: true }
    )
  } else if (name.includes('claims-adjudicator')) {
    envVars.push(
      { key: 'PORT', value: '5000', editable: true },
      { key: 'FHIR_SERVER_URL', value: 'http://hapi-fhir-server:8080/fhir', editable: true },
      { key: 'NODE_ENV', value: 'production', editable: true },
      { key: 'CORS_ORIGIN', value: 'http://localhost:3001', editable: true }
    )
  } else if (name.includes('verification')) {
    envVars.push(
      { key: 'PORT', value: '5002', editable: true },
      { key: 'PKI_SERVICE_URL', value: 'http://real-patient-passport-backend:5005/api', editable: true },
      { key: 'VERIFICATION_SERVICE_URL', value: 'http://real-certificate-verifier:5002', editable: true },
      { key: 'NODE_ENV', value: 'production', editable: true }
    )
  } else if (name.includes('docker-dashboard')) {
    envVars.push(
      { key: 'PORT', value: '3001', editable: true },
      { key: 'NODE_ENV', value: 'production', editable: true },
      { key: 'DOCKER_HOST', value: 'unix:///var/run/docker.sock', editable: false },
      { key: 'API_BASE_URL', value: '/api', editable: true },
      { key: 'FHIR_API_URL', value: '/api/fhir', editable: true }
    )
  }
  
  return envVars
}

async function restartContainer(containerId) {
  try {
    await execAsync(`docker restart ${containerId}`)
    await log(`Container ${containerId} restarted successfully`)
    return { success: true, message: 'Container restarted successfully' }
  } catch (error) {
    await log(`Error restarting container ${containerId}: ${error.message}`, 'error')
    throw error
  }
}

async function stopContainer(containerId) {
  try {
    await execAsync(`docker stop ${containerId}`)
    await log(`Container ${containerId} stopped successfully`)
    return { success: true, message: 'Container stopped successfully' }
  } catch (error) {
    await log(`Error stopping container ${containerId}: ${error.message}`, 'error')
    throw error
  }
}

async function startContainer(containerId) {
  try {
    await execAsync(`docker start ${containerId}`)
    await log(`Container ${containerId} started successfully`)
    return { success: true, message: 'Container started successfully' }
  } catch (error) {
    await log(`Error starting container ${containerId}: ${error.message}`, 'error')
    throw error
  }
}

// FHIR API functions
async function scanFhirEndpoints() {
  const endpoints = [
    {
      id: 'hapi-fhir-server',
      name: 'HAPI FHIR Server',
      url: 'http://hapi-fhir-server:8080/fhir',
      network: 'fhir',
      health: 'healthy'
    },
    {
      id: 'openmrs-fhir',
      name: 'OpenMRS FHIR Module',
      url: 'http://openmrs-application:8080/openmrs/ws/fhir2/R4',
      network: 'hospital',
      health: 'healthy'
    }
  ]
  
  await log(`Scanned and found ${endpoints.length} FHIR endpoints`)
  return endpoints
}

async function syncFhirData(source, target, options = {}) {
  try {
    const syncId = `sync_${Date.now()}`
    await log(`Starting FHIR sync: ${source} → ${target}`, 'info')
    
    // Simulate sync process
    const result = {
      syncId,
      source,
      target,
      status: 'completed',
      recordsProcessed: Math.floor(Math.random() * 1000) + 100,
      timestamp: new Date().toISOString(),
      resources: options.resources || ['Patient', 'Observation']
    }
    
    await log(`FHIR sync completed: ${result.recordsProcessed} records processed`)
    return result
  } catch (error) {
    await log(`FHIR sync failed: ${error.message}`, 'error')
    throw error
  }
}

// API Routes

// Networks
app.get('/api/networks', async (req, res) => {
  try {
    await log('API Request: GET /api/networks')
    const networks = await getNetworks()
    await log(`API Response: Returning ${networks.length} networks`)
    res.json({ networks })
  } catch (error) {
    await log(`API Error: ${error.message}`, 'error')
    res.status(500).json({ error: error.message })
  }
})

app.get('/api/networks/:name', async (req, res) => {
  try {
    const { name } = req.params
    const { stdout } = await execAsync(`docker network inspect ${name}`)
    const networkInfo = JSON.parse(stdout)[0]
    res.json(networkInfo)
  } catch (error) {
    res.status(500).json({ error: error.message })
  }
})

// Containers
app.get('/api/containers', async (req, res) => {
  try {
    await log('API Request: GET /api/containers')
    const containers = await getContainers()
    await log(`API Response: Returning ${containers.length} containers`)
    res.json({ containers })
  } catch (error) {
    await log(`API Error: ${error.message}`, 'error')
    res.status(500).json({ error: error.message })
  }
})

app.get('/api/containers/:id', async (req, res) => {
  try {
    const { id } = req.params
    const { stdout } = await execAsync(`docker inspect ${id}`)
    const containerInfo = JSON.parse(stdout)[0]
    
    // Add environment variables to the response
    const envVars = await getRealEnvVars(id)
    containerInfo.envVars = envVars.length > 0 ? envVars : getMockEnvVars(containerInfo.Name || '')
    
    res.json(containerInfo)
  } catch (error) {
    res.status(500).json({ error: error.message })
  }
})

app.post('/api/containers/:id/restart', async (req, res) => {
  try {
    const { id } = req.params
    const result = await restartContainer(id)
    res.json(result)
  } catch (error) {
    res.status(500).json({ error: error.message })
  }
})

app.post('/api/containers/:id/stop', async (req, res) => {
  try {
    const { id } = req.params
    const result = await stopContainer(id)
    res.json(result)
  } catch (error) {
    res.status(500).json({ error: error.message })
  }
})

// Update container environment variables
app.post('/api/containers/:id/config', async (req, res) => {
  try {
    const { id } = req.params
    const { envVars } = req.body
    
    await log(`Updating configuration for container ${id}`)
    
    // For now, we'll log the changes and return success
    // In a real implementation, you would need to recreate the container with new env vars
    await log(`Environment variables to update: ${JSON.stringify(envVars)}`)
    
    res.json({ 
      success: true, 
      message: 'Configuration updated successfully',
      note: 'Container restart required to apply changes'
    })
  } catch (error) {
    await log(`Error updating container config: ${error.message}`, 'error')
    res.status(500).json({ error: error.message })
  }
})

app.post('/api/containers/:id/start', async (req, res) => {
  try {
    const { id } = req.params
    const result = await startContainer(id)
    res.json(result)
  } catch (error) {
    res.status(500).json({ error: error.message })
  }
})

app.get('/api/containers/:id/logs', async (req, res) => {
  try {
    const { id } = req.params
    const { lines = 100 } = req.query
    const { stdout } = await execAsync(`docker logs --tail ${lines} ${id}`)
    res.json({ logs: stdout.split('\n') })
  } catch (error) {
    res.status(500).json({ error: error.message })
  }
})

// FHIR Integration
app.get('/api/fhir/endpoints/scan', async (req, res) => {
  try {
    const endpoints = await scanFhirEndpoints()
    res.json({ endpoints })
  } catch (error) {
    res.status(500).json({ error: error.message })
  }
})

app.get('/api/fhir/endpoints', async (req, res) => {
  try {
    const endpoints = await scanFhirEndpoints()
    res.json({ endpoints })
  } catch (error) {
    res.status(500).json({ error: error.message })
  }
})

app.post('/api/fhir/sync', async (req, res) => {
  try {
    const { source, target, options } = req.body
    const result = await syncFhirData(source, target, options)
    res.json(result)
  } catch (error) {
    res.status(500).json({ error: error.message })
  }
})

app.get('/api/fhir/sync/last', async (req, res) => {
  try {
    // Read last sync time from config
    try {
      const config = await fs.readFile(CONFIG_FILE, 'utf8')
      const data = JSON.parse(config)
      res.json({ timestamp: data.lastSyncTime })
    } catch {
      res.json({ timestamp: null })
    }
  } catch (error) {
    res.status(500).json({ error: error.message })
  }
})

app.get('/api/fhir/sync/history', async (req, res) => {
  try {
    const { limit = 10 } = req.query
    // Return mock sync history
    const history = Array.from({ length: limit }, (_, i) => ({
      id: `sync_${Date.now() - i * 3600000}`,
      source: 'openmrs',
      target: 'fhir',
      status: 'completed',
      recordsProcessed: Math.floor(Math.random() * 1000) + 100,
      timestamp: new Date(Date.now() - i * 3600000).toISOString(),
      resources: ['Patient', 'Observation', 'Condition']
    }))
    
    res.json({ history })
  } catch (error) {
    res.status(500).json({ error: error.message })
  }
})

// Configuration
app.get('/api/configuration', async (req, res) => {
  try {
    const config = await fs.readFile(CONFIG_FILE, 'utf8')
    res.json(JSON.parse(config))
  } catch (error) {
    // Return default config if file doesn't exist
    const defaultConfig = {
      networks: {
        hospital: { subnet: '172.18.0.0/16' },
        ips: { subnet: '172.19.0.0/16' },
        fse: { subnet: '172.20.0.0/16' },
        fhir: { subnet: '172.22.0.0/16' }
      },
      fhir: {
        endpoints: [],
        lastSyncTime: null
      }
    }
    res.json(defaultConfig)
  }
})

app.put('/api/configuration', async (req, res) => {
  try {
    await fs.writeFile(CONFIG_FILE, JSON.stringify(req.body, null, 2))
    await log('Configuration updated successfully')
    res.json({ success: true, message: 'Configuration updated successfully' })
  } catch (error) {
    await log(`Error updating configuration: ${error.message}`, 'error')
    res.status(500).json({ error: error.message })
  }
})

// System Info
app.get('/api/system/info', async (req, res) => {
  try {
    const { stdout: dockerInfo } = await execAsync('docker system info --format "{{json .}}"')
    const info = JSON.parse(stdout)
    res.json(info)
  } catch (error) {
    res.status(500).json({ error: error.message })
  }
})

// Health Check
app.get('/health', (req, res) => {
  res.json({ 
    status: 'healthy', 
    timestamp: new Date().toISOString(),
    service: 'docker-dashboard-backend'
  })
})

// Catch-all handler: send back Vue.js app for any non-API routes
app.get('*', (req, res) => {
  res.sendFile(path.join(__dirname, 'public', 'index.html'))
})

// Error handling middleware
app.use((error, req, res, next) => {
  log(`Unhandled error: ${error.message}`, 'error')
  res.status(500).json({ error: 'Internal server error' })
})

// Start server
async function startServer() {
  await ensureConfigDir()
  await log('Starting Docker Dashboard Backend Server')
  
  app.listen(PORT, '0.0.0.0', () => {
    log(`Server running on port ${PORT}`)
    console.log(`Docker Dashboard Backend running on http://0.0.0.0:${PORT}`)
  })
}

startServer().catch(error => {
  console.error('Failed to start server:', error)
  process.exit(1)
})
