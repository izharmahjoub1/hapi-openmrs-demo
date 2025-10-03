#!/bin/bash

# 3-Network Docker Implementation Startup Script
# HAPI OpenMRS Demo with Hospital, IPS, and FSE Networks

set -e

echo "🏥 Starting 3-Network Docker Implementation..."
echo "=============================================="

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Function to print colored output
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

# Check if Docker is running
print_status "Checking Docker daemon..."
if ! docker info >/dev/null 2>&1; then
    print_error "Docker daemon is not running. Please start Docker Desktop."
    exit 1
fi
print_success "Docker daemon is running"

# Create external networks if they don't exist
print_status "Creating external networks..."
for network in hospital ips fse; do
    if ! docker network ls | grep -q "$network"; then
        print_status "Creating network: $network"
        docker network create "$network"
        print_success "Network $network created"
    else
        print_success "Network $network already exists"
    fi
done

# Stop any existing containers
print_status "Stopping existing containers..."
docker-compose -f docker-compose-network-separated.yml down 2>/dev/null || true

# Build and start services
print_status "Building and starting services..."
docker-compose -f docker-compose-network-separated.yml up -d --build

# Wait for services to be healthy
print_status "Waiting for services to be healthy..."
sleep 30

# Check service status
print_status "Checking service status..."
docker-compose -f docker-compose-network-separated.yml ps

echo ""
echo "🎉 3-Network System Started Successfully!"
echo "=========================================="
echo ""
echo "📋 Service Endpoints:"
echo "====================="
echo "🏥 Hospital Network:"
echo "  • HAPI FHIR Server: http://localhost:8082/fhir"
echo "  • OpenMRS: http://localhost:8083/openmrs"
echo ""
echo "🛡️  IPS Network (Patient Passport):"
echo "  • Patient Passport UI: http://localhost:3000"
echo "  • Patient Passport API: http://localhost:5005"
echo "  • Certificate Verifier: http://localhost:5002"
echo ""
echo "💰 FSE Network (Financial Services):"
echo "  • FSE Frontend: http://localhost:3002"
echo "  • FSE Backend API: http://localhost:4000"
echo "  • Claims Adjudicator UI: http://localhost:3001"
echo "  • Claims Adjudicator API: http://localhost:5000"
echo "  • Claims FHIR Server: http://localhost:8084/fhir"
echo "  • MongoDB: localhost:27017"
echo ""
echo "🔧 Management Commands:"
echo "======================="
echo "• View logs: docker-compose -f docker-compose-network-separated.yml logs -f"
echo "• Stop services: docker-compose -f docker-compose-network-separated.yml down"
echo "• Restart services: docker-compose -f docker-compose-network-separated.yml restart"
echo "• View network info: docker network ls"
echo ""
print_success "3-Network implementation is ready!"


