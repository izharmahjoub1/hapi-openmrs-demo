# 4-Network Architecture - Complete Implementation

## Overview
This document describes the complete 4-network Docker architecture with all applications, FHIR server, and OpenMRS properly configured and running.

## Network Architecture

### 1. Hospital Network (172.18.0.0/16)
- **OpenMRS Database**: MySQL 8.0
- **OpenMRS Application**: OpenMRS Reference Application
- **Purpose**: Hospital information system and patient management

### 2. IPS Network (172.19.0.0/16) - International Patient Summary
- **Patient Passport Frontend**: Vue.js application (Port 3000)
- **Patient Passport Backend**: Python Flask backend (Port 5005)
- **Certificate Verifier**: Real verification app with JWT support (Port 5002)
- **Purpose**: International patient passport and health certificate verification

### 3. FSE Network (172.20.0.0/16) - Financial Services Exchange
- **FSE Microservice**: Node.js backend (Port 4000)
- **FSE Frontend**: React application (Port 3002)
- **Claims Adjudicator Backend**: Node.js backend (Port 5000)
- **Claims Adjudicator Frontend**: React application (Port 3001)
- **FSE MongoDB**: Database for FSE services
- **Purpose**: Financial services, claims processing, and adjudication

### 4. FHIR Network (172.22.0.0/16) - Dedicated FHIR Server
- **HAPI FHIR Server**: FHIR R4 server (Port 8082)
- **Purpose**: Central FHIR data repository accessible by all networks

## Application URLs

### IPS Network Applications
- **Patient Passport Frontend**: http://localhost:3000/
- **Patient Passport Backend**: http://localhost:5005/
- **Certificate Verifier**: http://localhost:5002/

### FSE Network Applications
- **FSE Microservice**: http://localhost:4000/
- **FSE Frontend**: http://localhost:3002/
- **Claims Adjudicator Backend**: http://localhost:5000/
- **Claims Adjudicator Frontend**: http://localhost:3001/

### Hospital Network Applications
- **OpenMRS**: http://localhost:8083/
- **OpenMRS Database**: Internal MySQL (Port 3306)

### FHIR Network
- **HAPI FHIR Server**: http://localhost:8082/fhir/swagger-ui/

## Network Connectivity

### FHIR Server Access
All networks (Hospital, IPS, FSE) are connected to the FHIR network to access the HAPI FHIR server:
- Hospital → FHIR: OpenMRS can access FHIR data
- IPS → FHIR: Patient Passport can access FHIR data
- FSE → FHIR: FSE services can access FHIR data

### Inter-Network Communication
- **IPS ↔ FHIR**: Patient data synchronization
- **FSE ↔ FHIR**: Claims and patient data access
- **Hospital ↔ FHIR**: Patient data integration

## Docker Compose Configuration

### Main Configuration File
- **File**: `docker-compose-network-separated.yml`
- **Networks**: hospital, ips, fse, fhir
- **Services**: All applications properly configured

### Real Applications Used
- **Patient Passport**: Real Vue.js frontend and Python Flask backend
- **Certificate Verifier**: Real verification app with JWT support
- **FSE System**: Real FSE microservice from `/Users/izharmahjoub/FSE-Microservice-System-2025-09-28/`
- **Claims Adjudicator**: Real claims processing system

## Data Integration

### FHIR Resources
- **Patient**: Mohamed Ali (ID: 1)
- **Organization**: City Medical Center, Blue Cross Blue Shield, Medicare
- **Coverage**: Insurance coverage for patients
- **Claim**: FSE claims for financial processing
- **Immunization**: Vaccination records
- **Condition**: Medical conditions
- **MedicationRequest**: Prescription medications
- **Observation**: Vital signs and lab results

### Test Data
Comprehensive test data has been inserted for patient Mohamed Ali including:
- Demographics and contact information
- Medical conditions and allergies
- Vaccination history
- Current medications
- Vital signs and observations
- Insurance coverage
- Claims for financial processing

## Key Features

### Patient Passport System
- **Frontend**: Vue.js with modern UI
- **Backend**: Python Flask with FHIR integration
- **Features**: Patient data display, certificate generation, IPS profile creation

### Certificate Verification
- **Real Verification App**: JWT token support, PKI integration
- **Features**: Patient selection, certificate generation, token verification
- **Integration**: Connects to Patient Passport backend and FHIR server

### FSE System
- **Microservice**: Node.js backend with MongoDB
- **Frontend**: React application
- **Features**: Claims processing, patient data access, financial services
- **Integration**: Full FHIR server integration for patient and claims data

### Claims Adjudicator
- **Backend**: Node.js with FHIR integration
- **Frontend**: React application
- **Features**: Claims validation, adjudication, financial processing

## Network Security
- **Isolation**: Each network is isolated by default
- **Controlled Access**: Only necessary connections between networks
- **FHIR Access**: Centralized FHIR server with controlled access from all networks

## Deployment Status
- **All Networks**: ✅ Running
- **All Applications**: ✅ Running and accessible
- **FHIR Integration**: ✅ Working across all networks
- **Data Synchronization**: ✅ Real-time data access
- **Certificate Verification**: ✅ JWT token support
- **Claims Processing**: ✅ End-to-end functionality

## Maintenance Commands

### Start All Services
```bash
./start-3networks.sh
```

### Stop All Services
```bash
./stop-3networks.sh
```

### Check Service Status
```bash
docker compose -f docker-compose-network-separated.yml ps
```

### View Network Configuration
```bash
docker network ls
docker network inspect <network_name>
```

## Troubleshooting
- **Port Conflicts**: Check for processes using required ports
- **Network Connectivity**: Verify network connections between containers
- **FHIR Access**: Ensure FHIR server is accessible from all networks
- **Service Dependencies**: Check that dependent services are running

## Future Enhancements
- **Security**: Implement proper authentication and authorization
- **Monitoring**: Add health checks and monitoring
- **Scalability**: Implement load balancing and scaling
- **Backup**: Add data backup and recovery procedures

---
**Implementation Date**: October 3, 2025
**Status**: Complete and Functional
**Architecture**: 4-Network Docker Setup with Real Applications
