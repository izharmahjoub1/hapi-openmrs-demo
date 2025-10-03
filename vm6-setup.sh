#!/bin/bash
# VM6 - HAPI FHIR & PostgreSQL & Bahmni Setup Script
# IP: 10.0.19.6

set -e

echo "📊 Configuration de VM6 - HAPI FHIR & PostgreSQL & Bahmni"
echo "========================================================"

# Variables
VM_IP="10.0.19.6"
POSTGRES_DB="hapi_fhir"
POSTGRES_USER="hapi_user"
POSTGRES_PASSWORD="hapi_password_secure"
BAHMNI_DB="bahmni"
BAHMNI_USER="bahmni"
BAHMNI_PASSWORD="bahmni_password_secure"

# Mise à jour du système
echo "📦 Mise à jour du système..."
sudo apt update && sudo apt upgrade -y

# Installation de Docker et Docker Compose
echo "🐳 Installation de Docker..."
curl -fsSL https://get.docker.com -o get-docker.sh
sudo sh get-docker.sh
sudo usermod -aG docker $USER
sudo systemctl enable docker
sudo systemctl start docker

# Installation de Docker Compose
echo "🔧 Installation de Docker Compose..."
sudo curl -L "https://github.com/docker/compose/releases/latest/download/docker-compose-$(uname -s)-$(uname -m)" -o /usr/local/bin/docker-compose
sudo chmod +x /usr/local/bin/docker-compose

# Création du répertoire de travail
echo "📁 Création du répertoire de travail..."
mkdir -p /opt/hajj-workflow/vm6
cd /opt/hajj-workflow/vm6

# Configuration Docker Compose pour VM6
cat > docker-compose.yml << EOF
version: "3.9"

services:
  # PostgreSQL pour HAPI FHIR
  postgres-hapi:
    image: postgres:15
    container_name: postgres-hapi
    environment:
      POSTGRES_DB: ${POSTGRES_DB}
      POSTGRES_USER: ${POSTGRES_USER}
      POSTGRES_PASSWORD: ${POSTGRES_PASSWORD}
    volumes:
      - postgres-hapi-data:/var/lib/postgresql/data
    ports:
      - "5432:5432"
    networks:
      - hajj-network
    restart: unless-stopped

  # PostgreSQL pour Bahmni
  postgres-bahmni:
    image: postgres:15
    container_name: postgres-bahmni
    environment:
      POSTGRES_DB: ${BAHMNI_DB}
      POSTGRES_USER: ${BAHMNI_USER}
      POSTGRES_PASSWORD: ${BAHMNI_PASSWORD}
    volumes:
      - postgres-bahmni-data:/var/lib/postgresql/data
    ports:
      - "5433:5432"
    networks:
      - hajj-network
    restart: unless-stopped

  # HAPI FHIR MPI (Master Patient Index)
  hapi-fhir:
    image: hapiproject/hapi:latest
    container_name: hapi-fhir-mpi
    environment:
      - hapi.fhir.server_address=http://${VM_IP}:8081/fhir
      - spring.datasource.url=jdbc:postgresql://postgres-hapi:5432/${POSTGRES_DB}
      - spring.datasource.username=${POSTGRES_USER}
      - spring.datasource.password=${POSTGRES_PASSWORD}
      - hibernate.dialect=org.hibernate.dialect.PostgreSQLDialect
    depends_on:
      - postgres-hapi
    ports:
      - "8081:8080"
    networks:
      - hajj-network
    restart: unless-stopped

  # Bahmni
  bahmni:
    image: bahmni/bahmni:latest
    container_name: bahmni-app
    environment:
      - DB_HOST=postgres-bahmni
      - DB_DATABASE=${BAHMNI_DB}
      - DB_USERNAME=${BAHMNI_USER}
      - DB_PASSWORD=${BAHMNI_PASSWORD}
      - JAVA_OPTS=-Xms512m -Xmx2g -XX:+UseG1GC
    depends_on:
      - postgres-bahmni
    ports:
      - "8080:8080"
    volumes:
      - bahmni-data:/opt/bahmni
    networks:
      - hajj-network
    restart: unless-stopped

  # Bahmni Publisher Service
  bahmni-publisher:
    image: python:3.11-slim
    container_name: bahmni-publisher
    working_dir: /app
    volumes:
      - ./scripts:/app
    command: python3 -m http.server 5002
    ports:
      - "5002:5002"
    depends_on:
      - bahmni
    networks:
      - hajj-network
    restart: unless-stopped

volumes:
  postgres-hapi-data:
  postgres-bahmni-data:
  bahmni-data:

networks:
  hajj-network:
    driver: bridge
    ipam:
      config:
        - subnet: 172.21.0.0/16
EOF

# Création du répertoire scripts
mkdir -p scripts

# Script de synchronisation Bahmni vers HAPI FHIR
cat > scripts/bahmni_to_fhir.py << 'EOF'
#!/usr/bin/env python3
import argparse
import base64
import json
import sys
import requests

def get_bahmni_session(base_url: str, user: str, password: str) -> requests.Session:
    s = requests.Session()
    token = base64.b64encode(f"{user}:{password}".encode()).decode()
    s.headers.update({"Authorization": f"Basic {token}"})
    s.headers.update({"Content-Type": "application/json"})
    return s

def fetch_bahmni_patients(session: requests.Session, base_url: str):
    url = f"{base_url}/openmrs/ws/rest/v1/patient"
    params = {"v": "full", "limit": 100}
    r = session.get(url, params=params, timeout=30)
    r.raise_for_status()
    return r.json()

def map_bahmni_patient_to_fhir(bahmni_patient: dict) -> dict:
    person = bahmni_patient.get("person", {})
    preferred_name = person.get("preferredName", {})
    
    display_name = preferred_name.get("display", "")
    name_parts = display_name.split()
    
    given = []
    family = ""
    if len(name_parts) >= 2:
        given = name_parts[:-1]
        family = name_parts[-1]
    elif len(name_parts) == 1:
        given = [name_parts[0]]
    
    gender = person.get("gender")
    birthdate = person.get("birthdate")
    
    if birthdate and "T" in birthdate:
        birthdate = birthdate.split("T")[0]

    fhir = {
        "resourceType": "Patient",
        "name": [{
            "use": "official",
            "family": family,
            "given": given
        }],
        "gender": {"M": "male", "F": "female"}.get(gender, None),
        "birthDate": birthdate
    }
    
    identifiers = bahmni_patient.get("identifiers", [])
    if identifiers:
        fhir["identifier"] = []
        for identifier in identifiers:
            identifier_display = identifier.get("display", "")
            if "Bahmni ID" in identifier_display or "Patient ID" in identifier_display:
                bahmni_id = identifier_display.split("=")[-1].strip()
                fhir["identifier"].append({
                    "use": "usual",
                    "system": "http://bahmni.org/patient",
                    "value": bahmni_id
                })
    
    fhir["extension"] = [{
        "url": "http://bahmni.org/fhir/StructureDefinition/bahmni-patient",
        "valueString": bahmni_patient.get("uuid", "")
    }]
    
    fhir = {k: v for k, v in fhir.items() if v}
    return fhir

def post_to_hapi_fhir(hapi_base: str, resource: dict):
    url = f"{hapi_base}/Patient"
    r = requests.post(url, json=resource, timeout=30)
    r.raise_for_status()
    return r.json()

def main():
    ap = argparse.ArgumentParser(description="Sync Bahmni patients to HAPI FHIR")
    ap.add_argument("--bahmni", required=True, help="Bahmni base URL")
    ap.add_argument("--user", required=True, help="Bahmni username")
    ap.add_argument("--password", required=True, help="Bahmni password")
    ap.add_argument("--hapi", required=True, help="HAPI FHIR base URL")
    ap.add_argument("--patient", default="", help="Bahmni patient UUID")
    args = ap.parse_args()

    s = get_bahmni_session(args.bahmni, args.user, args.password)

    if not args.patient:
        try:
            patients_data = fetch_bahmni_patients(s, args.bahmni)
            patients = patients_data.get("results", [])
            
            if not patients:
                print("No patients found in Bahmni", file=sys.stderr)
                sys.exit(1)
            
            synced_patients = []
            for patient in patients:
                try:
                    fhir_patient = map_bahmni_patient_to_fhir(patient)
                    res = post_to_hapi_fhir(args.hapi, fhir_patient)
                    
                    synced_patients.append({
                        "bahmni_uuid": patient.get("uuid", ""),
                        "bahmni_display": patient.get("display", ""),
                        "hapi_id": res.get("id")
                    })
                    print(f"Synced patient: {patient.get('display', patient.get('uuid'))} -> HAPI ID: {res.get('id')}")
                    
                except Exception as e:
                    print(f"Failed to sync patient {patient.get('uuid')}: {e}", file=sys.stderr)
            
            print(json.dumps({"synced_patients": synced_patients}, indent=2))
            
        except Exception as e:
            print(f"Failed to fetch patients from Bahmni: {e}", file=sys.stderr)
            sys.exit(1)
    else:
        # Sync single patient logic here
        pass

if __name__ == "__main__":
    main()
EOF

chmod +x scripts/bahmni_to_fhir.py

# Configuration du firewall
echo "🔥 Configuration du firewall..."
sudo ufw allow 8080/tcp
sudo ufw allow 8081/tcp
sudo ufw allow 5432/tcp
sudo ufw allow 5433/tcp
sudo ufw allow 5002/tcp
sudo ufw --force enable

# Configuration réseau
echo "🌐 Configuration réseau..."
sudo ip addr add ${VM_IP}/24 dev eth0 2>/dev/null || echo "IP déjà configurée"

# Démarrage des services
echo "🚀 Démarrage des services..."
docker compose up -d

# Attendre que les services soient prêts
echo "⏳ Attente du démarrage des services..."
sleep 60

# Test de connectivité
echo "🧪 Test de connectivité..."
if curl -f http://localhost:8081/fhir/metadata > /dev/null 2>&1; then
    echo "✅ HAPI FHIR MPI est accessible"
else
    echo "❌ HAPI FHIR MPI n'est pas accessible"
fi

if curl -f http://localhost:8080/openmrs > /dev/null 2>&1; then
    echo "✅ Bahmni est accessible"
else
    echo "❌ Bahmni n'est pas accessible"
fi

echo ""
echo "🎉 VM6 configurée avec succès!"
echo "📊 Services disponibles:"
echo "  - HAPI FHIR MPI: http://${VM_IP}:8081/fhir"
echo "  - Bahmni: http://${VM_IP}:8080/openmrs"
echo "  - PostgreSQL HAPI: ${VM_IP}:5432"
echo "  - PostgreSQL Bahmni: ${VM_IP}:5433"
echo "  - Bahmni Publisher: http://${VM_IP}:5002"
echo ""
echo "🔧 Pour démarrer les services: docker compose up -d"
echo "📋 Pour voir les logs: docker compose logs -f"
