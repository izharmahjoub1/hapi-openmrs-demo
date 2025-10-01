# HAPI OpenMRS Demo - Complete System Backup

**Backup Date**: October 1, 2025 - 23:48:12  
**Status**: Stable version with working Share QR Code functionality

## System Overview

This is a complete healthcare interoperability demo system that includes:

- **OpenMRS**: Electronic Medical Record System
- **HAPI FHIR**: FHIR-compliant data server
- **International Patient Passport**: Vue.js frontend for patient data
- **Digital Health Wallet**: Certificate management system
- **Certificate Verification Service**: JWT-based certificate verification
- **Claims Adjudicator**: Insurance claims processing demo

## Architecture

```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   Vue Frontend  │    │  Flask Backend  │    │  HAPI FHIR      │
│   (Port 3000)   │◄──►│  (Port 5005)    │◄──►│  (Port 8082)    │
└─────────────────┘    └─────────────────┘    └─────────────────┘
         │                       │                       │
         │                       │                       │
         ▼                       ▼                       ▼
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│ Certificate     │    │ Verification    │    │ OpenMRS         │
│ Verification    │    │ Service         │    │ (Port 8083)     │
│ (Port 5002)     │    │ (Port 5004)     │    │                 │
└─────────────────┘    └─────────────────┘    └─────────────────┘
```

## Quick Start

### Prerequisites

- Docker and Docker Compose
- Node.js (for local development)
- Python 3.11+ (for backend services)

### 1. Start Core Services

```bash
# Start HAPI FHIR, OpenMRS, and MySQL
docker-compose up -d hapi-fhir openmrs openmrs-db

# Wait for services to initialize (about 2-3 minutes)
docker-compose logs -f hapi-fhir
```

### 2. Start Vue Frontend

```bash
# Build and start Vue frontend container
docker-compose up -d frontend

# Or run locally (if you have Node.js)
cd vue-frontend/patient-passport-app
npm install
npm run serve
```

### 3. Start Enhanced Backend

```bash
# Start the enhanced Flask backend
python enhanced_vue_backend.py
# Runs on http://localhost:5005
```

### 4. Start Certificate Verification

```bash
# Start certificate verification service
python certificate_verifier.py
# Runs on http://localhost:5002
```

### 5. Access Applications

- **Patient Passport**: http://localhost:3000/
- **Digital Health Wallet**: http://localhost:3000/wallet
- **Certificate Verification**: http://localhost:5002/
- **HAPI FHIR**: http://localhost:8082/fhir
- **OpenMRS**: http://localhost:8083/openmrs

## Key Features Working

### ✅ Patient Passport

- Patient selection and search
- Clinical data display (conditions, medications, observations)
- IPS (International Patient Summary) generation
- Sync from OpenMRS FHIR functionality

### ✅ Digital Health Wallet

- Certificate generation and management
- QR code generation and display
- **Share QR Code button** (FIXED - now working properly)
- Multi-provider data sync
- Hajj certificate preparation

### ✅ Certificate System

- JWT-based certificate generation
- QR code generation with base64 images
- Certificate verification service
- In-memory certificate storage

### ✅ Data Integration

- OpenMRS to FHIR synchronization
- Comprehensive clinical data for Sara Akka
- Claims data integration
- Multi-resource FHIR bundles

## Sample Data

The system includes comprehensive test data for **Sara Akka** (Patient ID: 1):

### Clinical Data

- **4 Medical Conditions**: Diabetes, Hypertension, etc.
- **3 Medications**: Metformin, Lisinopril, etc.
- **6 Observations**: Blood pressure, glucose levels, etc.
- **2 Immunizations**: COVID-19 vaccines
- **1 Allergy**: Penicillin allergy

### Certificates

- **4+ Generated Certificates**: Available for testing
- **QR Codes**: Working with base64 image data
- **Verification URLs**: Linked to verification service

## API Endpoints

### Enhanced Backend (Port 5005)

```
GET  /api/patients                    # Get all patients
GET  /api/patients/{id}              # Get patient details
GET  /api/patients/{id}/clinical-data # Get clinical summary
POST /api/sync                       # Sync from FHIR
POST /api/certificates/request       # Request certificate
GET  /api/certificates/stored/{id}   # Get stored certificates
GET  /api/certificates/qr/{id}       # Generate QR code
```

### Verification Service (Port 5002)

```
GET  /api/patients                   # Get patients for verification
POST /api/certificate/check          # Check certificate
GET  /api/sample-token               # Generate sample token
```

## Troubleshooting

### Common Issues

1. **"Failed to load patients"**

   - Check if enhanced backend is running on port 5005
   - Verify Docker network connectivity

2. **"Share QR Code button not working"**

   - ✅ FIXED: Button status check updated to 'approved'
   - Certificates now properly enabled

3. **Port conflicts**

   - Stop conflicting services: `docker stop $(docker ps -q)`
   - Check port usage: `lsof -i :3000`

4. **Certificate storage**
   - Certificates are stored in-memory (lost on restart)
   - For persistence, implement database storage

### Logs and Debugging

```bash
# View all container logs
docker-compose logs -f

# View specific service logs
docker logs enhanced-backend -f
docker logs patient-passport-frontend -f

# Check service status
docker-compose ps
```

## Development Notes

### Recent Fixes Applied

1. **API Service Syntax**: Fixed missing closing braces and commas
2. **Button Status**: Updated certificate status check from 'valid' to 'approved'
3. **Modal Integration**: Properly connected Share QR Code to Vue modal system
4. **Network Configuration**: Fixed Docker networking and CORS issues

### File Structure

```
backup/
├── docker/                 # Docker configuration
├── vue-frontend/          # Vue.js application
├── flask-backends/        # Python Flask services
├── verification-service/   # Certificate verification
├── scripts/               # Data generation scripts
└── data/                  # Generated test data
```

## Production Considerations

### Security

- Change default JWT secrets
- Implement proper authentication
- Use HTTPS in production
- Validate all inputs

### Performance

- Implement database persistence
- Add caching layers
- Optimize FHIR queries
- Monitor resource usage

### Scalability

- Use external databases (PostgreSQL, MongoDB)
- Implement microservice architecture
- Add load balancing
- Container orchestration (Kubernetes)

## Support

For issues or questions:

1. Check the troubleshooting section above
2. Review container logs for errors
3. Verify all services are running on correct ports
4. Test API endpoints individually

---

**System Status**: ✅ STABLE - All major functionality working  
**Last Tested**: October 1, 2025  
**Share QR Code**: ✅ WORKING  
**Certificate System**: ✅ WORKING  
**FHIR Integration**: ✅ WORKING
