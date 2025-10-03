# 3-Network Docker Architecture

## Overview

This implementation provides a comprehensive healthcare system with three separate Docker networks for different functional domains:

1. **Hospital Network** - Core hospital systems (OpenMRS, HAPI FHIR)
2. **IPS Network** - Patient Passport & Health Certificates
3. **FSE Network** - Financial Services Exchange & Claims Processing

## Network Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                        HOST MACHINE                            │
├─────────────────────────────────────────────────────────────────┤
│                                                                 │
│  ┌─────────────────┐  ┌─────────────────┐  ┌─────────────────┐ │
│  │  HOSPITAL       │  │  IPS            │  │  FSE            │ │
│  │  NETWORK        │  │  NETWORK        │  │  NETWORK        │ │
│  │                 │  │                 │  │                 │ │
│  │  ┌─────────────┐│  │  ┌─────────────┐│  │  ┌─────────────┐│ │
│  │  │ OpenMRS     ││  │  │ Patient     ││  │  │ FSE         ││ │
│  │  │ :8083       ││  │  │ Passport    ││  │  │ Frontend    ││ │
│  │  └─────────────┘│  │  │ :3000       ││  │  │ :3002       ││ │
│  │                 │  │  └─────────────┘│  │  └─────────────┘│ │
│  │  ┌─────────────┐│  │                 │  │                 │ │
│  │  │ HAPI FHIR   ││  │  ┌─────────────┐│  │  ┌─────────────┐│ │
│  │  │ :8082       ││  │  │ Enhanced    ││  │  │ FSE         ││ │
│  │  └─────────────┘│  │  │ Backend     ││  │  │ Backend     ││ │
│  │                 │  │  │ :5005       ││  │  │ :4000       ││ │
│  │  ┌─────────────┐│  │  └─────────────┘│  │  └─────────────┘│ │
│  │  │ MySQL DB    ││  │                 │  │                 │ │
│  │  │ (internal)  ││  │  ┌─────────────┐│  │  ┌─────────────┐│ │
│  │  └─────────────┘│  │  │ Certificate ││  │  │ Claims      ││ │
│  └─────────────────┘  │  │ Verifier    ││  │  │ Adjudicator ││ │
│                       │  │ :5002       ││  │  │ UI :3001    ││ │
│                       │  └─────────────┘│  │  └─────────────┘│ │
│                       │                 │  │                 │ │
│                       │                 │  │  ┌─────────────┐│ │
│                       │                 │  │  │ Claims      ││ │
│                       │                 │  │  │ Adjudicator ││ │
│                       │                 │  │  │ Backend     ││ │
│                       │                 │  │  │ :5000       ││ │
│                       │                 │  │  └─────────────┘│ │
│                       │                 │  │                 │ │
│                       │                 │  │  ┌─────────────┐│ │
│                       │                 │  │  │ MongoDB     ││ │
│                       │                 │  │  │ :27017      ││ │
│                       │                 │  │  └─────────────┘│ │
│                       │                 │  │                 │ │
│                       │                 │  │  ┌─────────────┐│ │
│                       │                 │  │  │ HAPI FHIR   ││ │
│                       │                 │  │  │ Claims      ││ │
│                       │                 │  │  │ :8084       ││ │
│                       │                 │  │  └─────────────┘│ │
│                       └─────────────────┘  └─────────────────┘ │
└─────────────────────────────────────────────────────────────────┘
```

## Service Details

### Hospital Network

- **OpenMRS** (Port 8083): Hospital information system
- **HAPI FHIR Server** (Port 8082): Main FHIR server for hospital data
- **MySQL Database**: Internal database for OpenMRS

### IPS Network (International Patient Summary)

- **Patient Passport Frontend** (Port 3000): Vue.js application for patient health certificates
- **Enhanced Backend** (Port 5005): Python Flask API for patient passport services
- **Certificate Verifier** (Port 5002): Service for verifying health certificates

### FSE Network (Financial Services Exchange)

- **FSE Frontend** (Port 3002): React application for financial services
- **FSE Backend** (Port 4000): Node.js API for financial services
- **Claims Adjudicator Frontend** (Port 3001): React application for claims processing
- **Claims Adjudicator Backend** (Port 5000): Node.js API for claims adjudication
- **MongoDB** (Port 27017): Database for FSE services
- **HAPI FHIR Claims** (Port 8084): Dedicated FHIR server for claims processing

## Inter-Network Communication

- **HAPI FHIR Server** is connected to all three networks for data sharing
- **Enhanced Backend** connects to Hospital network to access FHIR data
- **FSE Backend** connects to Hospital network for patient data
- **Claims Adjudicator** connects to Hospital network for medical records

## Quick Start

1. **Start the system:**

   ```bash
   ./start-3networks.sh
   ```

2. **Access services:**

   - Hospital: http://localhost:8083/openmrs
   - Patient Passport: http://localhost:3000
   - FSE System: http://localhost:3002
   - Claims Adjudicator: http://localhost:3001

3. **Stop the system:**
   ```bash
   docker-compose -f docker-compose-network-separated.yml down
   ```

## Development

### Adding New Services

1. **Choose the appropriate network** based on functionality
2. **Add service to docker-compose-network-separated.yml**
3. **Create Dockerfile** in the service directory
4. **Update startup script** if needed

### Network Isolation

Each network provides:

- **Isolation**: Services in different networks cannot directly communicate
- **Security**: Controlled access through specific service connections
- **Scalability**: Independent scaling of network components

## Troubleshooting

### Common Issues

1. **Port conflicts**: Check that all ports are unique
2. **Network creation**: Ensure external networks exist
3. **Service dependencies**: Check health checks and dependencies
4. **Docker daemon**: Ensure Docker is running

### Useful Commands

```bash
# View all networks
docker network ls

# Inspect a specific network
docker network inspect hospital

# View service logs
docker-compose -f docker-compose-network-separated.yml logs -f [service-name]

# Check service health
docker-compose -f docker-compose-network-separated.yml ps
```

## Security Considerations

- **Network isolation** prevents unauthorized access between domains
- **External networks** provide controlled inter-service communication
- **Health checks** ensure service reliability
- **Volume mounts** are read-only where possible

## Performance

- **Separate networks** reduce broadcast traffic
- **Health checks** prevent cascading failures
- **Resource limits** can be added per service
- **Volume optimization** for data persistence

## Future Enhancements

- **Load balancing** for high availability
- **SSL/TLS** encryption for inter-service communication
- **Monitoring** and logging aggregation
- **Auto-scaling** based on load
- **Backup strategies** for persistent data


