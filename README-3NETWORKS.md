# 3-Network Docker Implementation

## Quick Start

### Prerequisites

- Docker Desktop installed and running
- Docker Compose v2.0+

### Start the System

```bash
./start-3networks.sh
```

### Stop the System

```bash
./stop-3networks.sh
```

## Service Endpoints

| Service                | URL                           | Network  | Description                   |
| ---------------------- | ----------------------------- | -------- | ----------------------------- |
| OpenMRS                | http://localhost:8083/openmrs | Hospital | Hospital Information System   |
| HAPI FHIR              | http://localhost:8082/fhir    | Hospital | Main FHIR Server              |
| Patient Passport UI    | http://localhost:3000         | IPS      | Health Certificate Management |
| Patient Passport API   | http://localhost:5005         | IPS      | Backend API                   |
| Certificate Verifier   | http://localhost:5002         | IPS      | Certificate Verification      |
| FSE Frontend           | http://localhost:3002         | FSE      | Financial Services UI         |
| FSE Backend            | http://localhost:4000         | FSE      | Financial Services API        |
| Claims Adjudicator UI  | http://localhost:3001         | FSE      | Claims Processing UI          |
| Claims Adjudicator API | http://localhost:5000         | FSE      | Claims Processing API         |
| Claims FHIR Server     | http://localhost:8084/fhir    | FSE      | Claims FHIR Server            |
| MongoDB                | localhost:27017               | FSE      | Database                      |

## Architecture

The system implements three separate Docker networks:

1. **Hospital Network**: Core hospital systems (OpenMRS, HAPI FHIR)
2. **IPS Network**: Patient Passport & Health Certificates
3. **FSE Network**: Financial Services Exchange & Claims Processing

## Key Features

- ✅ **Network Isolation**: Each domain operates in its own network
- ✅ **Inter-Network Communication**: Controlled access through specific services
- ✅ **Health Checks**: Automatic service health monitoring
- ✅ **Mock Services**: Ready-to-use mock implementations
- ✅ **Easy Management**: Simple start/stop scripts

## Development

### Adding New Services

1. Choose the appropriate network
2. Add service to `docker-compose-network-separated.yml`
3. Create Dockerfile in service directory
4. Update documentation

### Viewing Logs

```bash
# All services
docker-compose -f docker-compose-network-separated.yml logs -f

# Specific service
docker-compose -f docker-compose-network-separated.yml logs -f [service-name]
```

### Service Status

```bash
docker-compose -f docker-compose-network-separated.yml ps
```

## Troubleshooting

### Common Issues

1. **Port conflicts**: Ensure all ports are unique
2. **Docker daemon**: Make sure Docker Desktop is running
3. **Network issues**: Check if external networks exist

### Useful Commands

```bash
# View networks
docker network ls

# Inspect network
docker network inspect hospital

# View containers
docker ps -a

# Restart specific service
docker-compose -f docker-compose-network-separated.yml restart [service-name]
```

## Security

- Network isolation prevents unauthorized access
- External networks provide controlled communication
- Read-only volume mounts where possible
- Health checks ensure service reliability

## Performance

- Separate networks reduce broadcast traffic
- Health checks prevent cascading failures
- Optimized Docker images
- Efficient volume management

## Documentation

- [3-NETWORK-ARCHITECTURE.md](./3-NETWORK-ARCHITECTURE.md) - Detailed architecture documentation
- [docker-compose-network-separated.yml](./docker-compose-network-separated.yml) - Service configuration

## Support

For issues or questions:

1. Check the troubleshooting section
2. Review service logs
3. Verify Docker daemon status
4. Check network connectivity


