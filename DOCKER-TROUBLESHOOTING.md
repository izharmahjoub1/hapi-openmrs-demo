# Docker Troubleshooting Guide

## Common Issues and Solutions

### 1. Docker Daemon Not Running

**Symptoms:**

- Commands hang or timeout
- "Cannot connect to the Docker daemon" errors
- `docker ps` doesn't respond

**Solutions:**

#### macOS (Docker Desktop)

```bash
# Start Docker Desktop manually
open -a Docker

# Or restart Docker Desktop
killall Docker && open -a Docker

# Wait for Docker to start (check system tray)
# Then verify:
docker version
```

#### Linux

```bash
# Start Docker service
sudo systemctl start docker

# Enable Docker to start on boot
sudo systemctl enable docker

# Check status
sudo systemctl status docker
```

### 2. Docker Desktop Resource Issues

**Symptoms:**

- Slow performance
- Out of memory errors
- Containers failing to start

**Solutions:**

1. **Increase Resources in Docker Desktop:**

   - Open Docker Desktop
   - Go to Settings → Resources
   - Increase Memory (recommended: 8GB+)
   - Increase CPU (recommended: 4+ cores)
   - Increase Disk space

2. **Clean Up Docker:**

   ```bash
   # Remove unused containers, networks, images
   docker system prune -a

   # Remove unused volumes
   docker volume prune

   # Check disk usage
   docker system df
   ```

### 3. Port Conflicts

**Symptoms:**

- "Port already in use" errors
- Services not accessible

**Solutions:**

1. **Check what's using the port:**

   ```bash
   # macOS/Linux
   lsof -i :8080

   # Windows
   netstat -ano | findstr :8080
   ```

2. **Kill process using the port:**

   ```bash
   # Find PID and kill
   kill -9 <PID>
   ```

3. **Change port in docker-compose:**
   ```yaml
   ports:
     - "8081:8080" # Change external port
   ```

### 4. Network Issues

**Symptoms:**

- Containers can't communicate
- "Network not found" errors

**Solutions:**

1. **Recreate networks:**

   ```bash
   # Remove existing networks
   docker network rm hospital ips fse

   # Networks will be recreated by docker-compose
   docker-compose -f docker-compose-network-separated.yml up -d
   ```

2. **Check network connectivity:**

   ```bash
   # List networks
   docker network ls

   # Inspect network
   docker network inspect hospital
   ```

### 5. Build Issues

**Symptoms:**

- Build failures
- "No such file or directory" errors
- npm install failures

**Solutions:**

1. **Clear Docker cache:**

   ```bash
   # Remove all unused images
   docker image prune -a

   # Build without cache
   docker-compose -f docker-compose-network-separated.yml build --no-cache
   ```

2. **Check file permissions:**

   ```bash
   # Make scripts executable
   chmod +x *.sh

   # Check file ownership
   ls -la
   ```

### 6. Service Health Check Failures

**Symptoms:**

- Services start but fail health checks
- Containers restart repeatedly

**Solutions:**

1. **Check service logs:**

   ```bash
   # View logs for specific service
   docker-compose -f docker-compose-network-separated.yml logs -f hapi-fhir

   # View all logs
   docker-compose -f docker-compose-network-separated.yml logs
   ```

2. **Increase health check timeout:**
   ```yaml
   healthcheck:
     test: ["CMD", "curl", "-f", "http://localhost:8080/fhir/metadata"]
     interval: 30s
     timeout: 30s # Increase timeout
     retries: 5 # Increase retries
     start_period: 120s # Increase start period
   ```

### 7. Volume Mount Issues

**Symptoms:**

- "Permission denied" errors
- Files not found in containers

**Solutions:**

1. **Check volume mounts:**

   ```bash
   # List volumes
   docker volume ls

   # Inspect volume
   docker volume inspect <volume-name>
   ```

2. **Fix permissions:**

   ```bash
   # Change ownership (Linux/macOS)
   sudo chown -R $USER:$USER .

   # Or run with proper user
   docker-compose -f docker-compose-network-separated.yml run --user root <service>
   ```

## Manual Startup Process

If Docker Desktop is having issues, try this manual approach:

### Step 1: Verify Docker

```bash
# Check Docker version
docker --version
docker-compose --version

# Test Docker
docker run hello-world
```

### Step 2: Create Networks Manually

```bash
# Create networks
docker network create hospital
docker network create ips
docker network create fse

# Verify networks
docker network ls
```

### Step 3: Start Services One by One

```bash
# Start database first
docker-compose -f docker-compose-network-separated.yml up -d openmrs-db

# Wait for database to be ready
sleep 30

# Start FHIR server
docker-compose -f docker-compose-network-separated.yml up -d hapi-fhir

# Wait for FHIR server
sleep 60

# Start remaining services
docker-compose -f docker-compose-network-separated.yml up -d
```

### Step 4: Verify Services

```bash
# Check running containers
docker ps

# Check service health
docker-compose -f docker-compose-network-separated.yml ps

# Test endpoints
curl http://localhost:8082/fhir/metadata
curl http://localhost:5005/health
```

## Emergency Reset

If everything is broken, reset Docker:

```bash
# Stop all containers
docker stop $(docker ps -aq)

# Remove all containers
docker rm $(docker ps -aq)

# Remove all images
docker rmi $(docker images -q)

# Remove all networks
docker network prune -f

# Remove all volumes
docker volume prune -f

# Restart Docker Desktop
# Then run: ./start-3networks.sh
```

## Performance Optimization

### For Better Performance:

1. **Allocate More Resources:**

   - Memory: 8GB+ (recommended: 16GB)
   - CPU: 4+ cores
   - Disk: 100GB+ free space

2. **Use SSD Storage:**

   - Move Docker data to SSD
   - Use faster storage for volumes

3. **Optimize Docker Settings:**

   - Enable BuildKit
   - Use multi-stage builds
   - Optimize layer caching

4. **Monitor Resources:**

   ```bash
   # Monitor Docker stats
   docker stats

   # Check system resources
   docker system df
   ```

## Getting Help

If issues persist:

1. **Check Docker Desktop logs:**

   - macOS: `~/Library/Containers/com.docker.docker/Data/log/`
   - Windows: `%APPDATA%\Docker\log\`

2. **Update Docker Desktop:**

   - Download latest version
   - Restart after update

3. **Reset Docker Desktop:**

   - Settings → Troubleshoot → Reset to factory defaults

4. **Check system requirements:**
   - Ensure sufficient RAM and disk space
   - Update operating system
   - Check virtualization support


