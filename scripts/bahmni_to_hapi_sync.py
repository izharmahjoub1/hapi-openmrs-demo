#!/usr/bin/env python3
import argparse
import base64
import json
import sys
import requests

def get_bahmni_session(base_url: str, user: str, password: str) -> requests.Session:
    """Create authenticated session for Bahmni"""
    s = requests.Session()
    token = base64.b64encode(f"{user}:{password}".encode()).decode()
    s.headers.update({"Authorization": f"Basic {token}"})
    s.headers.update({"Content-Type": "application/json"})
    return s

def fetch_bahmni_patients(session: requests.Session, base_url: str):
    """Fetch all patients from Bahmni"""
    url = f"{base_url}/openmrs/ws/rest/v1/patient"
    params = {"v": "full", "limit": 100}
    r = session.get(url, params=params, timeout=30)
    r.raise_for_status()
    return r.json()

def map_bahmni_patient_to_fhir(bahmni_patient: dict) -> dict:
    """Map Bahmni patient data to FHIR Patient resource"""
    person = bahmni_patient.get("person", {})
    preferred_name = person.get("preferredName", {})
    
    # Extract name from display field (format: "John Doe")
    display_name = preferred_name.get("display", "")
    name_parts = display_name.split()
    
    given = []
    family = ""
    if len(name_parts) >= 2:
        given = name_parts[:-1]  # All parts except last
        family = name_parts[-1]   # Last part is family name
    elif len(name_parts) == 1:
        given = [name_parts[0]]
    
    gender = person.get("gender")
    birthdate = person.get("birthdate")
    
    # Format birthdate (remove time part if present)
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
    
    # Add identifiers from Bahmni patient
    identifiers = bahmni_patient.get("identifiers", [])
    if identifiers:
        fhir["identifier"] = []
        for identifier in identifiers:
            identifier_display = identifier.get("display", "")
            if "Bahmni ID" in identifier_display or "Patient ID" in identifier_display:
                # Extract ID from display like "Bahmni ID = 10000X"
                bahmni_id = identifier_display.split("=")[-1].strip()
                fhir["identifier"].append({
                    "use": "usual",
                    "system": "http://bahmni.org/patient",
                    "value": bahmni_id
                })
    
    # Add Bahmni-specific extensions
    fhir["extension"] = [{
        "url": "http://bahmni.org/fhir/StructureDefinition/bahmni-patient",
        "valueString": bahmni_patient.get("uuid", "")
    }]
    
    # Remove None fields
    fhir = {k: v for k, v in fhir.items() if v}
    return fhir

def post_to_hapi_fhir(hapi_base: str, resource: dict):
    """Post FHIR resource to HAPI FHIR server"""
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
    args = ap.parse_args()

    s = get_bahmni_session(args.bahmni, args.user, args.password)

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

if __name__ == "__main__":
    main()
