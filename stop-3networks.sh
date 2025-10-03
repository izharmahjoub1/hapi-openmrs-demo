#!/bin/bash

# 3-Network Docker Implementation Stop Script

set -e

echo "🛑 Stopping 3-Network Docker Implementation..."
echo "=============================================="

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

# Stop all services
print_status "Stopping all services..."
docker-compose -f docker-compose-network-separated.yml down

print_success "All services stopped"

# Optional: Remove networks (uncomment if needed)
# print_status "Removing networks..."
# docker network rm hospital ips fse 2>/dev/null || true
# print_success "Networks removed"

echo ""
print_success "3-Network system stopped successfully!"


