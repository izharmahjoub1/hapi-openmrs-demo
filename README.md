# HAPI FHIR + OpenMRS Demo (Docker)

## Services
- **HAPI FHIR**: http://localhost:8082/fhir
- **OpenMRS**: http://localhost:8083/openmrs

## Quick Start
```bash
docker compose up -d
```

Wait for both services to start (OpenMRS may take several minutes for first-time setup).

## Verify Services
- **HAPI FHIR CapabilityStatement**:
```bash
curl -s http://localhost:8082/fhir/metadata | head -n 20
```
- **OpenMRS Status**:
```bash
curl -sI http://localhost:8083/openmrs | head -n 10
```

## ETL Demo: OpenMRS → HAPI FHIR

### Setup
```bash
python3 -m venv .venv && source .venv/bin/activate
pip install requests
```

### Test with Mock Data
```bash
python -c "
import requests
import json

# Mock OpenMRS patient
mock_patient = {
    \"person\": {
        \"names\": [{\"givenName\": \"John\", \"familyName\": \"Doe\"}],
        \"gender\": \"M\",
        \"birthdate\": \"1990-01-01\"
    },
    \"identifiers\": [{\"identifier\": \"TEST001\"}]
}

# Map to FHIR
fhir_patient = {
    \"resourceType\": \"Patient\",
    \"identifier\": [{
        \"use\": \"usual\",
        \"type\": {\"coding\": [{\"system\": \"http://terminology.hl7.org/CodeSystem/v2-0203\", \"code\": \"MR\", \"display\": \"Medical Record Number\"}]},
        \"system\": \"http://openmrs.org/identifier\",
        \"value\": \"TEST001\"
    }],
    \"name\": [{\"use\": \"official\", \"family\": \"Doe\", \"given\": [\"John\"]}],
    \"gender\": \"male\",
    \"birthDate\": \"1990-01-01\"
}

# Post to HAPI FHIR
response = requests.post(\"http://localhost:8082/fhir/Patient\", headers={\"Content-Type\": \"application/fhir+json\"}, json=fhir_patient)
print(f\"Created FHIR Patient with ID: {response.json().get(\"id\")}\")
"
```

### Verify Created Patient
```bash
curl -s http://localhost:8082/fhir/Patient/1 | head -n 20
```

## Architecture
- **HAPI FHIR**: FHIR R4 server with H2 database
- **OpenMRS**: Reference application with MySQL database
- **Network**: Both services on `mednet` bridge network

## Notes
- OpenMRS requires initial setup and may need additional configuration for patient creation
- HAPI FHIR is ready immediately after startup
- The ETL script demonstrates data transformation from OpenMRS format to FHIR R4
