#!/bin/bash

# HAPI OpenMRS Demo - Setup Script
# This script restores the complete system from backup

set -e

echo "🏥 HAPI OpenMRS Demo - System Setup"
echo "=================================="

# Check prerequisites
echo "📋 Checking prerequisites..."

if ! command -v docker &> /dev/null; then
    echo "❌ Docker is not installed. Please install Docker first."
    exit 1
fi

if ! command -v docker-compose &> /dev/null; then
    echo "❌ Docker Compose is not installed. Please install Docker Compose first."
    exit 1
fi

echo "✅ Prerequisites check passed"

# Create main directory
MAIN_DIR="../hapi-openmrs-demo-restored"
echo "📁 Creating main directory: $MAIN_DIR"
mkdir -p "$MAIN_DIR"
cd "$MAIN_DIR"

# Copy Docker configuration
echo "🐳 Setting up Docker configuration..."
cp ../hapi-openmrs-demo-backup-*/docker/* .

# Copy Vue frontend
echo "🎨 Setting up Vue frontend..."
cp -r ../hapi-openmrs-demo-backup-*/vue-frontend/patient-passport-app ./patient-passport

# Copy Flask backends
echo "🐍 Setting up Flask backends..."
mkdir -p backend
cp ../hapi-openmrs-demo-backup-*/flask-backends/* backend/

# Copy verification service
echo "🔐 Setting up verification service..."
mkdir -p verification-service
cp ../hapi-openmrs-demo-backup-*/verification-service/* verification-service/

# Copy scripts and data
echo "📊 Setting up scripts and data..."
cp ../hapi-openmrs-demo-backup-*/scripts/* . 2>/dev/null || true
mkdir -p data
cp ../hapi-openmrs-demo-backup-*/data/* data/ 2>/dev/null || true

# Copy README
echo "📖 Copying documentation..."
cp ../hapi-openmrs-demo-backup-*/README.md .

# Set up environment
echo "⚙️  Setting up environment..."
cat > .env << EOF
# HAPI OpenMRS Demo Environment
VUE_APP_API_URL=http://localhost:5005/api
FHIR_SERVER_URL=http://localhost:8082/fhir
OPENMRS_URL=http://localhost:8083/openmrs
VERIFICATION_URL=http://localhost:5002
EOF

# Create requirements.txt for Python services
echo "📦 Creating Python requirements..."
cat > requirements.txt << EOF
Flask==3.1.2
requests==2.32.3
Flask-Cors==4.0.1
PyJWT==2.8.0
qrcode[pil]==8.2
EOF

# Make scripts executable
chmod +x *.py 2>/dev/null || true

echo ""
echo "🚀 Setup completed successfully!"
echo ""
echo "Next steps:"
echo "1. cd $MAIN_DIR"
echo "2. docker-compose up -d hapi-fhir openmrs openmrs-db"
echo "3. python backend/enhanced_vue_backend.py &"
echo "4. python verification-service/certificate_verifier.py &"
echo "5. docker-compose up -d frontend"
echo ""
echo "Access the applications:"
echo "- Patient Passport: http://localhost:3000/"
echo "- Digital Health Wallet: http://localhost:3000/wallet"
echo "- Certificate Verification: http://localhost:5002/"
echo "- HAPI FHIR: http://localhost:8082/fhir"
echo ""
echo "For detailed instructions, see README.md"
