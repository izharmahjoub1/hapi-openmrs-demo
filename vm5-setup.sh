#!/bin/bash
# VM5 - OpenMRS & MySQL Setup Script
# IP: 10.0.19.5

set -e

echo "🏥 Configuration de VM5 - OpenMRS & MySQL"
echo "========================================"

# Variables
VM_IP="10.0.19.5"
MYSQL_ROOT_PASSWORD="root_password_secure"
MYSQL_DATABASE="openmrs"
MYSQL_USER="openmrs_user"
MYSQL_PASSWORD="openmrs_password_secure"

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
mkdir -p /opt/hajj-workflow/vm5
cd /opt/hajj-workflow/vm5

# Configuration Docker Compose pour VM5
cat > docker-compose.yml << EOF
version: "3.9"

services:
  mysql:
    image: mysql:8.0
    container_name: openmrs-mysql
    environment:
      MYSQL_ROOT_PASSWORD: ${MYSQL_ROOT_PASSWORD}
      MYSQL_DATABASE: ${MYSQL_DATABASE}
      MYSQL_USER: ${MYSQL_USER}
      MYSQL_PASSWORD: ${MYSQL_PASSWORD}
    command: [ "--default-authentication-plugin=mysql_native_password", "--character-set-server=utf8", "--collation-server=utf8_general_ci" ]
    volumes:
      - mysql-data:/var/lib/mysql
    ports:
      - "3306:3306"
    networks:
      - hajj-network
    restart: unless-stopped

  openmrs:
    image: openmrs/openmrs-reference-application-distro:latest
    container_name: openmrs-app
    environment:
      - DB_HOST=mysql
      - DB_DATABASE=${MYSQL_DATABASE}
      - DB_USERNAME=${MYSQL_USER}
      - DB_PASSWORD=${MYSQL_PASSWORD}
      - DB_CREATE_TABLES=true
      - DB_AUTO_UPDATE=true
      - JAVA_OPTS=-Xms512m -Xmx2g -XX:+UseG1GC -XX:MaxGCPauseMillis=200
    depends_on:
      - mysql
    ports:
      - "8080:8080"
    networks:
      - hajj-network
    restart: unless-stopped
    volumes:
      - openmrs-data:/opt/openmrs

  openmrs-publisher:
    image: python:3.11-slim
    container_name: openmrs-publisher
    working_dir: /app
    volumes:
      - ./scripts:/app
    command: python3 -m http.server 5001
    ports:
      - "5001:5001"
    depends_on:
      - openmrs
    networks:
      - hajj-network
    restart: unless-stopped

volumes:
  mysql-data:
  openmrs-data:

networks:
  hajj-network:
    driver: bridge
    ipam:
      config:
        - subnet: 172.20.0.0/16
EOF

# Création du répertoire scripts
mkdir -p scripts

# Script de synchronisation OpenMRS vers HAPI FHIR
cat > scripts/openmrs_to_fhir.py << 'EOF'
#!/usr/bin/env python3
import argparse
import base64
import json
import sys
import requests

def get_openmrs_session(base_url: str, user: str, password: str) -> requests.Session:
    s = requests.Session()
    token = base64.b64encode(f"{user}:{password}".encode()).decode()
    s.headers.update({"Authorization": f"Basic {token}"})
    return s

def fetch_openmrs_patient(session: requests.Session, base_url: str, uuid: str):
    url = f"{base_url}/ws/rest/v1/patient/{uuid}"
    r = session.get(url, timeout=30)
    r.raise_for_status()
    return r.json()

def map_patient_to_fhir(openmrs_patient: dict) -> dict:
    person = openmrs_patient.get("person", {})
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
    
    identifiers = openmrs_patient.get("identifiers", [])
    if identifiers:
        fhir["identifier"] = []
        for identifier in identifiers:
            identifier_display = identifier.get("display", "")
            if "OpenMRS ID" in identifier_display:
                openmrs_id = identifier_display.split("=")[-1].strip()
                fhir["identifier"].append({
                    "use": "usual",
                    "system": "http://openmrs.org/openmrs/patient",
                    "value": openmrs_id
                })
    
    fhir = {k: v for k, v in fhir.items() if v}
    return fhir

def post_to_hapi_fhir(hapi_base: str, resource: dict):
    url = f"{hapi_base}/Patient"
    r = requests.post(url, json=resource, timeout=30)
    r.raise_for_status()
    return r.json()

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--openmrs", required=True, help="OpenMRS base URL")
    ap.add_argument("--user", required=True)
    ap.add_argument("--password", required=True)
    ap.add_argument("--hapi", required=True, help="HAPI FHIR base URL")
    ap.add_argument("--patient", default="", help="OpenMRS patient UUID")
    args = ap.parse_args()

    s = get_openmrs_session(args.openmrs, args.user, args.password)

    if not args.patient:
        known_uuids = [
            "e0379a6b-9832-49da-83dd-c3ff3fc6bad3",
            "4c2b45f8-1b67-405e-b239-037eebfc39e4",
            "5efee3c6-be52-46e8-8201-78f528e7ebde"
        ]
        
        synced_patients = []
        for uuid in known_uuids:
            try:
                patient = fetch_openmrs_patient(s, args.openmrs, uuid)
                fhir_patient = map_patient_to_fhir(patient)
                res = post_to_hapi_fhir(args.hapi, fhir_patient)
                synced_patients.append({
                    "openmrs_uuid": uuid,
                    "openmrs_display": patient.get("display", ""),
                    "hapi_id": res.get("id")
                })
                print(f"Synced patient: {patient.get('display', uuid)} -> HAPI ID: {res.get('id')}")
            except Exception as e:
                print(f"Failed to sync patient {uuid}: {e}", file=sys.stderr)
        
        print(json.dumps({"synced_patients": synced_patients}, indent=2))
    else:
        patient = fetch_openmrs_patient(s, args.openmrs, args.patient)
        fhir_patient = map_patient_to_fhir(patient)
        res = post_to_hapi_fhir(args.hapi, fhir_patient)
        print(json.dumps({"openmrs_uuid": args.patient, "posted_to_hapi": res.get("id")}, indent=2))

if __name__ == "__main__":
    main()
EOF

chmod +x scripts/openmrs_to_fhir.py

# Configuration du firewall
echo "🔥 Configuration du firewall..."
sudo ufw allow 8080/tcp
sudo ufw allow 3306/tcp
sudo ufw allow 5001/tcp
sudo ufw --force enable

# Configuration réseau
echo "🌐 Configuration réseau..."
sudo ip addr add ${VM_IP}/24 dev eth0 2>/dev/null || echo "IP déjà configurée"

# Démarrage des services
echo "🚀 Démarrage des services..."
docker compose up -d

# Attendre que les services soient prêts
echo "⏳ Attente du démarrage des services..."
sleep 30

# Test de connectivité
echo "🧪 Test de connectivité..."
if curl -f http://localhost:8080/openmrs > /dev/null 2>&1; then
    echo "✅ OpenMRS est accessible"
else
    echo "❌ OpenMRS n'est pas accessible"
fi

if docker exec openmrs-mysql mysql -u${MYSQL_USER} -p${MYSQL_PASSWORD} -e "SELECT 1" > /dev/null 2>&1; then
    echo "✅ MySQL est accessible"
else
    echo "❌ MySQL n'est pas accessible"
fi

echo ""
echo "🎉 VM5 configurée avec succès!"
echo "📊 Services disponibles:"
echo "  - OpenMRS: http://${VM_IP}:8080/openmrs"
echo "  - MySQL: ${VM_IP}:3306"
echo "  - OpenMRS Publisher: http://${VM_IP}:5001"
echo ""
echo "🔧 Pour démarrer les services: docker compose up -d"
echo "📋 Pour voir les logs: docker compose logs -f"
