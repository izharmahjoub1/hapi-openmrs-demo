#!/bin/bash

# 3-Network Setup Verification Script

echo "🔍 Verifying 3-Network Docker Setup..."
echo "======================================"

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

# Check if we're in the right directory
if [ ! -f "docker-compose-network-separated.yml" ]; then
    print_error "docker-compose-network-separated.yml not found. Please run from the correct directory."
    exit 1
fi

print_success "Found docker-compose-network-separated.yml"

# Check for required files
required_files=(
    "Dockerfile.enhanced-backend"
    "Dockerfile.vue-frontend"
    "Dockerfile.fse-backend"
    "Dockerfile.fse-frontend"
    "Dockerfile.claims-backend"
    "Dockerfile.claims-frontend"
    "start-3networks.sh"
    "stop-3networks.sh"
    "README-3NETWORKS.md"
    "3-NETWORK-ARCHITECTURE.md"
)

print_status "Checking required files..."
for file in "${required_files[@]}"; do
    if [ -f "$file" ]; then
        print_success "✓ $file"
    else
        print_error "✗ $file (missing)"
    fi
done

# Check for service directories
service_dirs=(
    "patient-passport"
    "verification-service"
    "fse-frontend"
    "claims-frontend"
)

print_status "Checking service directories..."
for dir in "${service_dirs[@]}"; do
    if [ -d "$dir" ]; then
        print_success "✓ $dir/"
    else
        print_error "✗ $dir/ (missing)"
    fi
done

# Check for package.json files in frontend directories
frontend_dirs=("patient-passport" "fse-frontend" "claims-frontend")
print_status "Checking frontend package.json files..."
for dir in "${frontend_dirs[@]}"; do
    if [ -f "$dir/package.json" ]; then
        print_success "✓ $dir/package.json"
    else
        print_error "✗ $dir/package.json (missing)"
    fi
done

# Check for requirements.txt in backend directories
backend_files=("verification-service/requirements.txt" "requirements.txt")
print_status "Checking backend requirements files..."
for file in "${backend_files[@]}"; do
    if [ -f "$file" ]; then
        print_success "✓ $file"
    else
        print_error "✗ $file (missing)"
    fi
done

# Check for mock backend files
mock_files=("fse-backend-mock.js" "claims-backend-mock.js")
print_status "Checking mock backend files..."
for file in "${mock_files[@]}"; do
    if [ -f "$file" ]; then
        print_success "✓ $file"
    else
        print_error "✗ $file (missing)"
    fi
done

# Check for .dockerignore files
dockerignore_files=(".dockerignore" "patient-passport/.dockerignore" "verification-service/.dockerignore" "fse-frontend/.dockerignore" "claims-frontend/.dockerignore")
print_status "Checking .dockerignore files..."
for file in "${dockerignore_files[@]}"; do
    if [ -f "$file" ]; then
        print_success "✓ $file"
    else
        print_error "✗ $file (missing)"
    fi
done

# Validate docker-compose configuration
print_status "Validating docker-compose configuration..."
if docker-compose -f docker-compose-network-separated.yml config >/dev/null 2>&1; then
    print_success "✓ docker-compose configuration is valid"
else
    print_error "✗ docker-compose configuration has errors"
    print_status "Running config validation to see errors:"
    docker-compose -f docker-compose-network-separated.yml config
fi

# Check for port conflicts in docker-compose
print_status "Checking for port conflicts..."
ports=$(grep -E "^\s*-\s*\"[0-9]+:" docker-compose-network-separated.yml | sed 's/.*"\([0-9]*\):.*/\1/' | sort)
unique_ports=$(echo "$ports" | uniq)
if [ "$ports" = "$unique_ports" ]; then
    print_success "✓ No port conflicts detected"
else
    print_warning "⚠ Potential port conflicts detected"
    echo "Used ports: $ports"
fi

# Check network configuration
print_status "Checking network configuration..."
networks=$(grep -E "^\s*-\s*[a-zA-Z]" docker-compose-network-separated.yml | grep -v "condition:" | sort | uniq)
expected_networks=("hospital" "ips" "fse")
for network in "${expected_networks[@]}"; do
    if echo "$networks" | grep -q "$network"; then
        print_success "✓ Network $network configured"
    else
        print_error "✗ Network $network not found"
    fi
done

echo ""
echo "🎯 Setup Verification Complete!"
echo "==============================="
echo ""
echo "📋 Next Steps:"
echo "1. Ensure Docker Desktop is running"
echo "2. Run: ./start-3networks.sh"
echo "3. Access services at the documented URLs"
echo "4. Use: ./stop-3networks.sh to stop"
echo ""
echo "📚 Documentation:"
echo "- README-3NETWORKS.md - Quick start guide"
echo "- 3-NETWORK-ARCHITECTURE.md - Detailed architecture"
echo ""


