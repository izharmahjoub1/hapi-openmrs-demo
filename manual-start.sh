#!/bin/bash

# Manual 3-Network Startup Script
# Use this when Docker Desktop is having issues

set -e

echo "🔧 Manual 3-Network Startup Process"
echo "===================================="

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

print_status() {
    echo -e "${BLUE}[INFO]${NC} $1"
}

print_success() {
    echo -e "${GREEN}[SUCCESS]${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

print_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# Step 1: Check Docker
print_status "Step 1: Checking Docker..."
if ! command -v docker &> /dev/null; then
    print_error "Docker is not installed"
    exit 1
fi

if ! command -v docker-compose &> /dev/null; then
    print_error "Docker Compose is not installed"
    exit 1
fi

print_success "Docker and Docker Compose are available"

# Step 2: Test Docker daemon
print_status "Step 2: Testing Docker daemon..."
if timeout 10 docker info >/dev/null 2>&1; then
    print_success "Docker daemon is responding"
else
    print_warning "Docker daemon is not responding"
    print_status "Please start Docker Desktop and try again"
    print_status "On macOS: open -a Docker"
    print_status "On Linux: sudo systemctl start docker"
    exit 1
fi

# Step 3: Create networks manually
print_status "Step 3: Creating networks..."
networks=("hospital" "ips" "fse")
for network in "${networks[@]}"; do
    if docker network ls | grep -q "$network"; then
        print_success "Network $network already exists"
    else
        print_status "Creating network: $network"
        if docker network create "$network"; then
            print_success "Network $network created"
        else
            print_error "Failed to create network $network"
            exit 1
        fi
    fi
done

# Step 4: Stop existing containers
print_status "Step 4: Stopping existing containers..."
docker-compose -f docker-compose-network-separated.yml down 2>/dev/null || true
print_success "Existing containers stopped"

# Step 5: Start services in order
print_status "Step 5: Starting services in dependency order..."

# Start databases first
print_status "Starting databases..."
docker-compose -f docker-compose-network-separated.yml up -d openmrs-db fse-mongo
print_success "Databases started"

# Wait for databases
print_status "Waiting for databases to be ready..."
sleep 30

# Start FHIR servers
print_status "Starting FHIR servers..."
docker-compose -f docker-compose-network-separated.yml up -d hapi-fhir hapi-fhir-claims
print_success "FHIR servers started"

# Wait for FHIR servers
print_status "Waiting for FHIR servers to be ready..."
sleep 60

# Start backend services
print_status "Starting backend services..."
docker-compose -f docker-compose-network-separated.yml up -d enhanced-backend fse-backend claims-adjudicator-backend certificate-verifier
print_success "Backend services started"

# Wait for backends
print_status "Waiting for backend services to be ready..."
sleep 30

# Start OpenMRS
print_status "Starting OpenMRS..."
docker-compose -f docker-compose-network-separated.yml up -d openmrs
print_success "OpenMRS started"

# Start frontend services
print_status "Starting frontend services..."
docker-compose -f docker-compose-network-separated.yml up -d patient-passport-frontend fse-frontend claims-adjudicator-frontend
print_success "Frontend services started"

# Step 6: Check service status
print_status "Step 6: Checking service status..."
sleep 30

echo ""
echo "📊 Service Status:"
echo "=================="
docker-compose -f docker-compose-network-separated.yml ps

echo ""
echo "🔍 Health Check Results:"
echo "========================"

# Check key endpoints
endpoints=(
    "http://localhost:8082/fhir/metadata:HAPI FHIR Server"
    "http://localhost:5005/health:Patient Passport Backend"
    "http://localhost:5002/health:Certificate Verifier"
    "http://localhost:4000/health:FSE Backend"
    "http://localhost:5000/health:Claims Adjudicator Backend"
)

for endpoint in "${endpoints[@]}"; do
    url=$(echo "$endpoint" | cut -d: -f1-2)
    name=$(echo "$endpoint" | cut -d: -f3)
    
    if curl -s -f "$url" >/dev/null 2>&1; then
        print_success "✓ $name ($url)"
    else
        print_warning "⚠ $name ($url) - not responding"
    fi
done

echo ""
echo "🎉 Manual Startup Complete!"
echo "=========================="
echo ""
echo "📋 Service Endpoints:"
echo "====================="
echo "🏥 Hospital Network:"
echo "  • OpenMRS: http://localhost:8083/openmrs"
echo "  • HAPI FHIR: http://localhost:8082/fhir"
echo ""
echo "🛡️  IPS Network:"
echo "  • Patient Passport: http://localhost:3000"
echo "  • Backend API: http://localhost:5005"
echo "  • Certificate Verifier: http://localhost:5002"
echo ""
echo "💰 FSE Network:"
echo "  • FSE Frontend: http://localhost:3002"
echo "  • FSE Backend: http://localhost:4000"
echo "  • Claims Adjudicator UI: http://localhost:3001"
echo "  • Claims Adjudicator API: http://localhost:5000"
echo "  • Claims FHIR: http://localhost:8084/fhir"
echo ""
echo "🔧 Management Commands:"
echo "======================="
echo "• View logs: docker-compose -f docker-compose-network-separated.yml logs -f"
echo "• Stop services: ./stop-3networks.sh"
echo "• Restart service: docker-compose -f docker-compose-network-separated.yml restart [service-name]"
echo ""
print_success "3-Network system is ready!"


