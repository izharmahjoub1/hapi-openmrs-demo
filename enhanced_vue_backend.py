#!/usr/bin/env python3
"""
Enhanced Vue Backend - Complete working backend with FHIR connectivity and certificate management
"""
from flask import Flask, jsonify, request
from flask_cors import CORS
import requests
import json
from datetime import datetime, timedelta
import uuid
import os
import jwt
import qrcode
from io import BytesIO
import base64

app = Flask(__name__)

# Enable CORS for all routes
CORS(app, origins=['http://localhost:3000', 'http://127.0.0.1:3000'])

# FHIR server configuration
# Use host.docker.internal to access host services from Docker container
if os.path.exists('/.dockerenv'):
    FHIR_BASE_URL = "http://host.docker.internal:8082/fhir"
else:
    FHIR_BASE_URL = "http://localhost:8082/fhir"

# JWT configuration for certificates
JWT_SECRET = "super-secret-key-for-certificates"
JWT_ALGORITHM = "HS256"

# In-memory storage for certificates
stored_certificates = {}

class FHIRClient:
    def __init__(self, base_url):
        self.base_url = base_url.rstrip('/')
        
    def get_patients(self):
        """Get all patients from FHIR server"""
        try:
            response = requests.get(f"{self.base_url}/Patient")
            if response.status_code == 200:
                return response.json()
            return None
        except Exception as e:
            print(f"Error fetching patients: {e}")
            return None
    
    def get_patient(self, patient_id):
        """Get specific patient by ID"""
        try:
            response = requests.get(f"{self.base_url}/Patient/{patient_id}")
            if response.status_code == 200:
                return response.json()
            return None
        except Exception as e:
            print(f"Error fetching patient {patient_id}: {e}")
            return None
    
    def get_patient_conditions(self, patient_id):
        """Get conditions for a patient"""
        try:
            response = requests.get(f"{self.base_url}/Condition?patient={patient_id}")
            if response.status_code == 200:
                return response.json()
            return None
        except Exception as e:
            print(f"Error fetching conditions for patient {patient_id}: {e}")
            return None
    
    def get_patient_claims(self, patient_id):
        """Get claims for a patient"""
        try:
            response = requests.get(f"{self.base_url}/Claim?patient={patient_id}")
            if response.status_code == 200:
                return response.json()
            return None
        except Exception as e:
            print(f"Error fetching claims for patient {patient_id}: {e}")
            return None
    
    def get_patient_medications(self, patient_id):
        """Get medications for a patient"""
        try:
            response = requests.get(f"{self.base_url}/MedicationStatement?patient={patient_id}")
            if response.status_code == 200:
                return response.json()
            return None
        except Exception as e:
            print(f"Error fetching medications for patient {patient_id}: {e}")
            return None
    
    def get_patient_observations(self, patient_id):
        """Get observations for a patient"""
        try:
            response = requests.get(f"{self.base_url}/Observation?patient={patient_id}")
            if response.status_code == 200:
                return response.json()
            return None
        except Exception as e:
            print(f"Error fetching observations for patient {patient_id}: {e}")
            return None
    
    def get_patient_immunizations(self, patient_id):
        """Get immunizations for a patient"""
        try:
            response = requests.get(f"{self.base_url}/Immunization?patient={patient_id}")
            if response.status_code == 200:
                return response.json()
            return None
        except Exception as e:
            print(f"Error fetching immunizations for patient {patient_id}: {e}")
            return None
    
    def get_patient_allergies(self, patient_id):
        """Get allergies for a patient"""
        try:
            response = requests.get(f"{self.base_url}/AllergyIntolerance?patient={patient_id}")
            if response.status_code == 200:
                return response.json()
            return None
        except Exception as e:
            print(f"Error fetching allergies for patient {patient_id}: {e}")
            return None

def _extract_name(patient):
    """Extract patient name from FHIR resource"""
    if not patient or 'name' not in patient:
        return "Unknown"
    
    names = patient.get('name', [])
    if not names:
        return "Unknown"
    
    name = names[0]
    given = name.get('given', [])
    family = name.get('family', '')
    
    if given and family:
        return f"{' '.join(given)} {family}"
    elif family:
        return family
    elif given:
        return ' '.join(given)
    else:
        return "Unknown"

def _extract_address(patient):
    """Extract patient address from FHIR resource"""
    if not patient or 'address' not in patient:
        return None
    
    addresses = patient.get('address', [])
    if not addresses:
        return None
    
    address = addresses[0]
    parts = []
    
    if address.get('line'):
        parts.extend(address['line'])
    if address.get('city'):
        parts.append(address['city'])
    if address.get('state'):
        parts.append(address['state'])
    if address.get('postalCode'):
        parts.append(address['postalCode'])
    if address.get('country'):
        parts.append(address['country'])
    
    return ', '.join(parts) if parts else None

def _extract_phone(patient):
    """Extract patient phone from FHIR resource"""
    if not patient or 'telecom' not in patient:
        return None
    
    telecoms = patient.get('telecom', [])
    for telecom in telecoms:
        if telecom.get('system') == 'phone':
            return telecom.get('value')
    return None

# Initialize FHIR client
fhir_client = FHIRClient(FHIR_BASE_URL)

@app.route('/api/patients')
def get_patients():
    """Get all patients from FHIR server"""
    try:
        patients_bundle = fhir_client.get_patients()
        if not patients_bundle:
            return jsonify([])
        
        patients = []
        for entry in patients_bundle.get('entry', []):
            patient = entry.get('resource', {})
            patients.append({
                'id': patient.get('id', ''),
                'name': _extract_name(patient),
                'gender': patient.get('gender', ''),
                'birthDate': patient.get('birthDate', ''),
                'address': _extract_address(patient),
                'phone': _extract_phone(patient)
            })
        
        return jsonify(patients)
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/patients/<patient_id>')
def get_patient(patient_id):
    """Get specific patient"""
    try:
        patient = fhir_client.get_patient(patient_id)
        if not patient:
            return jsonify({"error": "Patient not found"}), 404
        
        return jsonify({
            'id': patient.get('id', ''),
            'name': _extract_name(patient),
            'gender': patient.get('gender', ''),
            'birthDate': patient.get('birthDate', ''),
            'address': _extract_address(patient),
            'phone': _extract_phone(patient)
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/patients/<patient_id>/clinical-data')
def get_patient_clinical_data(patient_id):
    """Simple clinical data endpoint that matches what Vue frontend expects"""
    try:
        # Get patient data
        patient = fhir_client.get_patient(patient_id)
        if not patient:
            return jsonify({"error": "Patient not found"}), 404
        
        # Get conditions
        conditions_bundle = fhir_client.get_patient_conditions(patient_id)
        conditions = []
        if conditions_bundle:
            for entry in conditions_bundle.get("entry", []):
                condition = entry.get("resource", {})
                code = condition.get("code", {}).get("coding", [{}])[0]
                conditions.append({
                    "id": condition.get("id", ""),
                    "code": code.get("code", ""),
                    "display": code.get("display", ""),
                    "clinicalStatus": condition.get("clinicalStatus", {}).get("coding", [{}])[0].get("display", "Unknown"),
                    "verificationStatus": condition.get("verificationStatus", {}).get("coding", [{}])[0].get("display", "Unknown"),
                    "onsetDateTime": condition.get("onsetDateTime", ""),
                    "recordedDate": condition.get("recordedDate", "")
                })
        
        # Get medications from MedicationStatement resources
        medications_bundle = fhir_client.get_patient_medications(patient_id)
        medications = []
        if medications_bundle and medications_bundle.get("entry"):
            for entry in medications_bundle.get("entry", []):
                medication = entry.get("resource", {})
                med_code = medication.get("medicationCodeableConcept", {})
                coding = med_code.get("coding", [{}])[0] if med_code.get("coding") else {}
                dosage = medication.get("dosage", [{}])[0] if medication.get("dosage") else {}
                
                medications.append({
                    "id": medication.get("id", ""),
                    "medication": coding.get("display", med_code.get("text", "")),
                    "status": medication.get("status", ""),
                    "dosageInstruction": [{
                        "text": dosage.get("text", ""),
                        "dose": {
                            "value": dosage.get("doseAndRate", [{}])[0].get("doseQuantity", {}).get("value", ""),
                            "unit": dosage.get("doseAndRate", [{}])[0].get("doseQuantity", {}).get("unit", "")
                        }
                    }],
                    "authoredOn": medication.get("effectiveDateTime", "")
                })
        
        # Also get medications from claims if available
        claims_bundle = fhir_client.get_patient_claims(patient_id)
        if claims_bundle:
            for entry in claims_bundle.get("entry", []):
                claim = entry.get("resource", {})
                items = claim.get("item", [])
                for item in items:
                    service = item.get("productOrService", {})
                    coding = service.get("coding", [{}])[0] if service.get("coding") else {}
                    if coding.get("display") and any(med_keyword in coding.get("display", "").lower() 
                        for med_keyword in ["mg", "tablet", "capsule", "oral"]):
                        medications.append({
                            "id": f"{claim.get('id', '')}-{item.get('sequence', '')}",
                            "medication": coding.get("display", ""),
                            "quantity": f"{item.get('quantity', {}).get('value', 1)} {item.get('quantity', {}).get('unit', '')}",
                            "status": "active"
                        })
        
        # Get observations (vital signs and lab results)
        observations_bundle = fhir_client.get_patient_observations(patient_id)
        vital_signs = []
        lab_results = []
        if observations_bundle and observations_bundle.get("entry"):
            for entry in observations_bundle.get("entry", []):
                observation = entry.get("resource", {})
                code = observation.get("code", {})
                coding = code.get("coding", [{}])[0] if code.get("coding") else {}
                
                obs_data = {
                    "id": observation.get("id", ""),
                    "code": coding.get("display", ""),
                    "effectiveDateTime": observation.get("effectiveDateTime", ""),
                    "value": observation.get("valueQuantity", {}),
                    "interpretation": observation.get("interpretation", [{}])[0].get("coding", [{}])[0].get("display", "") if observation.get("interpretation") else ""
                }
                
                # Categorize as vital signs or lab results
                category = observation.get("category", [{}])[0].get("coding", [{}])[0].get("code", "")
                if category == "vital-signs":
                    vital_signs.append(obs_data)
                elif category == "laboratory":
                    lab_results.append(obs_data)
        
        # Get immunizations
        immunizations_bundle = fhir_client.get_patient_immunizations(patient_id)
        vaccinations = []
        if immunizations_bundle and immunizations_bundle.get("entry"):
            for entry in immunizations_bundle.get("entry", []):
                immunization = entry.get("resource", {})
                vaccine_code = immunization.get("vaccineCode", {})
                coding = vaccine_code.get("coding", [{}])[0] if vaccine_code.get("coding") else {}
                
                vaccinations.append({
                    "id": immunization.get("id", ""),
                    "vaccineType": coding.get("display", vaccine_code.get("text", "")),
                    "status": immunization.get("status", ""),
                    "immunizationDate": immunization.get("occurrenceDateTime", ""),
                    "series": immunization.get("doseQuantity", {}).get("value", ""),
                    "manufacturer": immunization.get("manufacturer", {}).get("display", "")
                })
        
        # Get allergies
        allergies_bundle = fhir_client.get_patient_allergies(patient_id)
        allergies = []
        if allergies_bundle and allergies_bundle.get("entry"):
            for entry in allergies_bundle.get("entry", []):
                allergy = entry.get("resource", {})
                code = allergy.get("code", {})
                coding = code.get("coding", [{}])[0] if code.get("coding") else {}
                
                allergies.append({
                    "id": allergy.get("id", ""),
                    "code": coding.get("display", code.get("text", "")),
                    "criticality": allergy.get("criticality", ""),
                    "onsetDateTime": allergy.get("onsetDateTime", ""),
                    "reaction": allergy.get("reaction", [{}])[0].get("manifestation", [{}])[0].get("text", "") if allergy.get("reaction") else ""
                })
        
        name = patient.get("name", [{}])[0]
        patient_name = f"{' '.join(name.get('given', []))} {name.get('family', '')}".strip()
        
        return jsonify({
            "patient": {
                "id": patient_id,
                "name": patient_name,
                "birthDate": patient.get("birthDate", ""),
                "gender": patient.get("gender", "")
            },
            "conditions": conditions,
            "medications": medications,
            "vital_signs": vital_signs,
            "lab_results": lab_results,
            "vaccinations": vaccinations,
            "allergies": allergies,
            "summary": {
                "total_conditions": len(conditions),
                "total_medications": len(medications),
                "total_vaccinations": len(vaccinations),
                "vital_signs_count": len(vital_signs),
                "lab_results_count": len(lab_results),
                "last_updated": datetime.now().isoformat()
            }
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/patients/<patient_id>/ips-analysis')
def analyze_ips_fields(patient_id):
    """Analyze IPS fields and provide completeness analysis"""
    try:
        # Get patient data
        patient = fhir_client.get_patient(patient_id)
        if not patient:
            return jsonify({"error": "Patient not found"}), 404
        
        # Get all clinical data
        conditions_bundle = fhir_client.get_patient_conditions(patient_id)
        medications_bundle = fhir_client.get_patient_medications(patient_id)
        observations_bundle = fhir_client.get_patient_observations(patient_id)
        immunizations_bundle = fhir_client.get_patient_immunizations(patient_id)
        allergies_bundle = fhir_client.get_patient_allergies(patient_id)
        
        # Analyze each IPS section
        sections = {
            "Patient Demographics": {
                "description": "Basic patient information",
                "loinc_code": "11450-4",
                "count": 1 if patient else 0,
                "has_data": bool(patient),
                "required": True,
                "fields": ["name", "birthDate", "gender", "address", "telecom"]
            },
            "Medical Conditions": {
                "description": "Active and historical medical conditions",
                "loinc_code": "11450-4",
                "count": conditions_bundle.get("total", 0) if conditions_bundle else 0,
                "has_data": bool(conditions_bundle and conditions_bundle.get("total", 0) > 0),
                "required": True,
                "fields": ["condition", "clinicalStatus", "onsetDateTime"]
            },
            "Medications": {
                "description": "Current and historical medications",
                "loinc_code": "11450-4",
                "count": medications_bundle.get("total", 0) if medications_bundle else 0,
                "has_data": bool(medications_bundle and medications_bundle.get("total", 0) > 0),
                "required": True,
                "fields": ["medication", "status", "dosageInstruction"]
            },
            "Vital Signs": {
                "description": "Current vital signs measurements",
                "loinc_code": "8716-3",
                "count": len([obs for obs in (observations_bundle.get("entry", []) if observations_bundle else []) 
                             if obs.get("resource", {}).get("category", [{}])[0].get("coding", [{}])[0].get("code") == "vital-signs"]),
                "has_data": bool(observations_bundle),
                "required": False,
                "fields": ["bloodPressure", "heartRate", "bodyWeight", "bodyHeight"]
            },
            "Laboratory Results": {
                "description": "Recent laboratory test results",
                "loinc_code": "11502-2",
                "count": len([obs for obs in (observations_bundle.get("entry", []) if observations_bundle else []) 
                             if obs.get("resource", {}).get("category", [{}])[0].get("coding", [{}])[0].get("code") == "laboratory"]),
                "has_data": bool(observations_bundle),
                "required": False,
                "fields": ["glucose", "cholesterol", "hemoglobin"]
            },
            "Immunizations": {
                "description": "Vaccination history",
                "loinc_code": "11369-6",
                "count": immunizations_bundle.get("total", 0) if immunizations_bundle else 0,
                "has_data": bool(immunizations_bundle and immunizations_bundle.get("total", 0) > 0),
                "required": False,
                "fields": ["vaccine", "date", "status"]
            },
            "Allergies": {
                "description": "Known allergies and adverse reactions",
                "loinc_code": "48765-2",
                "count": allergies_bundle.get("total", 0) if allergies_bundle else 0,
                "has_data": bool(allergies_bundle and allergies_bundle.get("total", 0) > 0),
                "required": False,
                "fields": ["allergen", "reaction", "severity"]
            }
        }
        
        # Calculate completeness score
        required_sections = [name for name, section in sections.items() if section["required"]]
        available_required = sum(1 for name in required_sections if sections[name]["has_data"])
        completeness_score = int((available_required / len(required_sections)) * 100) if required_sections else 0
        
        return jsonify({
            "patient_id": patient_id,
            "sections": sections,
            "completeness_score": completeness_score,
            "total_sections": len(sections),
            "available_sections": sum(1 for section in sections.values() if section["has_data"]),
            "analysis_date": datetime.now().isoformat()
        })
        
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/patients/<patient_id>/immunizations')
def get_patient_immunizations(patient_id):
    """Get immunizations for a patient (mock data)"""
    try:
        # Return empty immunizations for now
        return jsonify([])
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/ips/<patient_id>')
def get_ips(patient_id):
    """Get IPS profile with clinical data from FHIR"""
    try:
        # Get patient data
        patient = fhir_client.get_patient(patient_id)
        if not patient:
            return jsonify({"error": "Patient not found"}), 404
        
        # Get conditions
        conditions_bundle = fhir_client.get_patient_conditions(patient_id)
        conditions = []
        if conditions_bundle:
            for entry in conditions_bundle.get("entry", []):
                condition = entry.get("resource", {})
                code = condition.get("code", {}).get("coding", [{}])[0]
                conditions.append({
                    "id": condition.get("id", ""),
                    "code": code.get("code", ""),
                    "display": code.get("display", ""),
                    "clinicalStatus": condition.get("clinicalStatus", {}).get("coding", [{}])[0].get("display", "Unknown"),
                    "verificationStatus": condition.get("verificationStatus", {}).get("coding", [{}])[0].get("display", "Unknown"),
                    "onsetDateTime": condition.get("onsetDateTime", ""),
                    "recordedDate": condition.get("recordedDate", "")
                })
        
        # Get claims for medications
        claims_bundle = fhir_client.get_patient_claims(patient_id)
        medications = []
        if claims_bundle:
            for entry in claims_bundle.get("entry", []):
                claim = entry.get("resource", {})
                items = claim.get("item", [])
                for item in items:
                    service = item.get("productOrService", {})
                    coding = service.get("coding", [{}])[0] if service.get("coding") else {}
                    if coding.get("display") and any(med_keyword in coding.get("display", "").lower() 
                        for med_keyword in ["mg", "tablet", "capsule", "oral"]):
                        medications.append({
                            "id": f"{claim.get('id', '')}-{item.get('sequence', '')}",
                            "medication": coding.get("display", ""),
                            "quantity": f"{item.get('quantity', {}).get('value', 1)} {item.get('quantity', {}).get('unit', '')}",
                            "status": "active"
                        })
        
        # Create IPS bundle
        ips_data = {
            "resourceType": "Bundle",
            "type": "document",
            "timestamp": datetime.now().isoformat(),
            "entry": [
                {
                    "resource": {
                        "resourceType": "Patient",
                        "id": patient_id,
                        "name": patient.get("name", []),
                        "gender": patient.get("gender", ""),
                        "birthDate": patient.get("birthDate", ""),
                        "address": patient.get("address", []),
                        "telecom": patient.get("telecom", [])
                    }
                }
            ]
        }
        
        # Add conditions to IPS
        for condition in conditions:
            ips_data["entry"].append({
                "resource": {
                    "resourceType": "Condition",
                    "id": condition["id"],
                    "code": {
                        "coding": [{
                            "code": condition["code"],
                            "display": condition["display"]
                        }]
                    },
                    "clinicalStatus": {
                        "coding": [{
                            "display": condition["status"]
                        }]
                    },
                    "recordedDate": condition["recordedDate"]
                }
            })
        
        # Add medications to IPS
        for medication in medications:
            ips_data["entry"].append({
                "resource": {
                    "resourceType": "MedicationStatement",
                    "id": medication["id"],
                    "medicationCodeableConcept": {
                        "text": medication["name"]
                    },
                    "status": medication["status"],
                    "dosage": [{
                        "text": medication["quantity"]
                    }]
                }
            })
        
        return jsonify(ips_data)
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/ips/<patient_id>/analysis')
def analyze_ips(patient_id):
    """Analyze IPS completeness"""
    try:
        # Get patient data
        patient = fhir_client.get_patient(patient_id)
        if not patient:
            return jsonify({"error": "Patient not found"}), 404
        
        # Get clinical data
        conditions_bundle = fhir_client.get_patient_conditions(patient_id)
        claims_bundle = fhir_client.get_patient_claims(patient_id)
        
        # Analyze sections
        sections = {
            "Patient Demographics": {
                "required": True,
                "has_data": bool(patient),
                "completeness": 100 if patient else 0
            },
            "Medical Conditions": {
                "required": True,
                "has_data": bool(conditions_bundle and conditions_bundle.get("entry")),
                "completeness": 100 if conditions_bundle and conditions_bundle.get("entry") else 0
            },
            "Current Medications": {
                "required": True,
                "has_data": bool(claims_bundle and claims_bundle.get("entry")),
                "completeness": 100 if claims_bundle and claims_bundle.get("entry") else 0
            },
            "Immunizations": {
                "required": False,
                "has_data": False,
                "completeness": 0
            },
            "Vital Signs": {
                "required": False,
                "has_data": False,
                "completeness": 0
            }
        }
        
        filled_sections = sum(1 for section in sections.values() if section["has_data"])
        total_sections = len(sections)
        
        return jsonify({
            "sections": sections,
            "overall_completeness": (filled_sections / total_sections) * 100,
            "filled_sections": filled_sections
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/sync', methods=['POST', 'OPTIONS'])
def sync_fhir():
    """FHIR sync endpoint - Pull data from HAPI FHIR"""
    if request.method == 'OPTIONS':
        # Handle CORS preflight request
        return '', 200
    
    try:
        # Pull all patient data from HAPI FHIR
        patients_bundle = fhir_client.get_patients()
        if patients_bundle and patients_bundle.get("entry"):
            # Extract patient data from FHIR bundle
            synced_patients = []
            for entry in patients_bundle["entry"]:
                patient_resource = entry["resource"]
                patient_data = {
                    "id": patient_resource.get("id"),
                    "name": _extract_name(patient_resource),
                    "birthDate": patient_resource.get("birthDate"),
                    "gender": patient_resource.get("gender"),
                    "address": _extract_address(patient_resource),
                    "phone": _extract_phone(patient_resource)
                }
                synced_patients.append(patient_data)
            
            # Also pull clinical data (conditions and claims) for each patient
            clinical_data = {}
            for patient in synced_patients:
                patient_id = patient["id"]
                conditions = fhir_client.get_patient_conditions(patient_id)
                claims = fhir_client.get_patient_claims(patient_id)
                
                clinical_data[patient_id] = {
                    "conditions": len(conditions.get("entry", [])) if conditions else 0,
                    "claims": len(claims.get("entry", [])) if claims else 0,
                    "has_clinical_data": (conditions and len(conditions.get("entry", [])) > 0) or (claims and len(claims.get("entry", [])) > 0)
                }
            
            return jsonify({
                "status": "ok",
                "message": "FHIR sync completed successfully - Data pulled from HAPI FHIR",
                "fhirServer": FHIR_BASE_URL,
                "syncedAt": datetime.now().isoformat(),
                "totalPatients": len(synced_patients),
                "patients": synced_patients,
                "clinicalData": clinical_data,
                "syncType": "pull_from_fhir"
            })
        else:
            return jsonify({
                "status": "error",
                "message": "No patients found in HAPI FHIR server"
            }), 500
    except Exception as e:
        return jsonify({
            "status": "error",
            "message": f"FHIR sync failed: {str(e)}"
        }), 500

@app.route('/api/test')
def test_connection():
    """Simple test endpoint for Vue frontend"""
    return jsonify({
        "status": "ok",
        "message": "Backend connection successful",
        "timestamp": datetime.now().isoformat(),
        "cors_enabled": True
    })

# Certificate Management Endpoints
@app.route("/api/certificates/request", methods=["POST"])
def request_certificate():
    """Request a new certificate and generate a JWT token"""
    try:
        request_data = request.get_json()
        patient_id = request_data.get("patientId")
        purpose = request_data.get("purpose", "general")
        
        # Fetch patient data from FHIR
        patient = fhir_client.get_patient(patient_id)
        if not patient:
            return jsonify({"error": "Patient not found"}), 404

        # Prepare payload for JWT
        payload = {
            "iss": "DigitalHealthWalletBackend",
            "aud": "CertificateVerifier",
            "sub": patient_id,
            "iat": datetime.utcnow(),
            "exp": datetime.utcnow() + timedelta(days=365), # Valid for 1 year
            "purpose": purpose,
            "patient": {
                "id": patient_id,
                "name": _extract_name(patient),
                "birthDate": patient.get("birthDate"),
                "gender": patient.get("gender")
            },
            "health_data": {
                "demographics": request_data.get("selectedData", {}).get("demographics", {}),
                "clinical": request_data.get("selectedData", {}).get("clinical", {})
            },
            "metadata": {
                "ips_completeness_score": 85 # Mock score
            }
        }
        
        # Generate JWT token
        token = jwt.encode(payload, JWT_SECRET, algorithm=JWT_ALGORITHM)
        
        # Generate QR code
        qr = qrcode.QRCode(
            version=1,
            error_correction=qrcode.constants.ERROR_CORRECT_L,
            box_size=10,
            border=4,
        )
        qr.add_data(token)
        qr.make(fit=True)

        img = qr.make_image(fill_color="black", back_color="white")
        
        # Convert to base64
        buffer = BytesIO()
        img.save(buffer, format="PNG")
        buffer.seek(0)
        qr_code_base64 = base64.b64encode(buffer.getvalue()).decode('utf-8')

        certificate_id = f"cert-{uuid.uuid4().hex[:8]}"
        
        certificate_request = {
            "id": certificate_id,
            "patientId": patient_id,
            "purpose": purpose,
            "status": "approved",
            "createdAt": datetime.now().isoformat(),
            "expiresAt": payload["exp"].isoformat(),
            "token": token, # Include the JWT token
            "qrCode": qr_code_base64, # Include the QR code
            "verificationUrl": f"http://localhost:5004/api/verify/{certificate_id}" # Link to verifier
        }
        
        # Store the certificate
        stored_certificates[certificate_id] = certificate_request
        
        # Return in format expected by verification service
        response_data = {
            "requestId": certificate_id,
            "status": "issued",
            "certificate": {
                "token": token,
                "id": certificate_id,
                "patientId": patient_id,
                "purpose": purpose,
                "status": "approved",
                "createdAt": certificate_request["createdAt"],
                "expiresAt": certificate_request["expiresAt"],
                "qrCode": qr_code_base64,
                "verificationUrl": certificate_request["verificationUrl"]
            }
        }
        
        return jsonify(response_data), 201
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route("/api/certificates/hajj", methods=["POST"])
def prepare_hajj_certificate():
    """Prepare enhanced Hajj certificate"""
    try:
        request_data = request.get_json()
        patient_id = request_data.get("patientId")
        purpose = request_data.get("purpose", "hajj")
        
        # Get patient data for enhanced certificate
        patient = fhir_client.get_patient(patient_id)
        
        # Create enhanced Hajj certificate
        certificate_request = {
            "id": f"hajj-cert-{uuid.uuid4().hex[:8]}",
            "patientId": patient_id,
            "purpose": purpose,
            "status": "approved",
            "createdAt": datetime.now().isoformat(),
            "expiresAt": (datetime.now() + timedelta(days=180)).isoformat(),
            "type": "hajj_health_certificate",
            "data": {
                "demographics": {
                    "name": _extract_name(patient) if patient else "Unknown",
                    "gender": patient.get("gender", "unknown") if patient else "unknown",
                    "birthDate": patient.get("birthDate", "") if patient else "",
                    "address": _extract_address(patient) if patient else "",
                    "phone": _extract_phone(patient) if patient else ""
                },
                "clinical": {
                    "conditions": True,
                    "medications": True,
                    "immunizations": True,
                    "vital_signs": False
                }
            }
        }
        
        enhanced_data = {
            "patient_data": {
                "name": _extract_name(patient) if patient else "Unknown",
                "gender": patient.get("gender", "unknown") if patient else "unknown",
                "birthDate": patient.get("birthDate", "") if patient else "",
                "address": _extract_address(patient) if patient else "",
                "phone": _extract_phone(patient) if patient else ""
            }
        }
        
        return jsonify({
            "certificate": certificate_request,
            "enhanced_data": enhanced_data
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route("/api/certificates/<patient_id>")
def get_stored_certificates(patient_id):
    """Get stored certificates for a patient"""
    try:
        # Mock stored certificates
        stored_certificates = [
            {
                "id": f"stored-cert-{uuid.uuid4().hex[:8]}",
                "patientId": patient_id,
                "type": "health_certificate",
                "status": "active",
                "createdAt": datetime.now().isoformat(),
                "expiresAt": (datetime.now() + timedelta(days=300)).isoformat(),
                "purpose": "general",
                "data": {
                    "demographics": True,
                    "clinical": True
                }
            }
        ]
        
        return jsonify(stored_certificates)
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route("/api/certificates/details/<certificate_id>")
def get_certificate_details(certificate_id):
    """Get detailed information for a specific certificate"""
    try:
        # Mock certificate details - in a real app, this would fetch from database
        certificate_details = {
            "id": certificate_id,
            "patientId": "6",  # Assuming patient 6 for now
            "type": "health_certificate",
            "status": "active",
            "purpose": "general",
            "issued_at": datetime.now().isoformat(),
            "expires_at": (datetime.now() + timedelta(days=300)).isoformat(),
            "createdAt": datetime.now().isoformat(),
            "patient": {
                "id": "6",
                "name": "Sara Akka",
                "birthDate": "1990-05-15",
                "gender": "female",
                "address": "123 Main St, City, State",
                "phone": "+1-555-0123"
            },
            "health_data": {
                "demographics": {
                    "name": True,
                    "birth_date": True,
                    "gender": True,
                    "address": True,
                    "phone": True
                },
                "clinical": {
                    "conditions": True,
                    "medications": True,
                    "allergies": False,
                    "vital_signs": False
                }
            },
            "metadata": {
                "ips_completeness_score": 85
            }
        }
        
        return jsonify(certificate_details)
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route("/api/certificates/qr/<certificate_id>")
def generate_certificate_qr(certificate_id):
    """Generate QR code for a certificate"""
    try:
        # Check if certificate exists in stored certificates
        if certificate_id in stored_certificates:
            cert_data = stored_certificates[certificate_id]
            
            # Return the actual QR code that was generated when the certificate was created
            qr_data = {
                "certificate_id": certificate_id,
                "verification_url": cert_data.get("verificationUrl", f"http://localhost:5004/api/verify/{certificate_id}"),
                "qr_code_data": cert_data.get("qrCode", ""),  # This is the base64 QR code image
                "expires_at": cert_data.get("expiresAt", ""),
                "patient_id": cert_data.get("patientId", ""),
                "status": cert_data.get("status", "")
            }
            
            return jsonify(qr_data)
        else:
            # Certificate not found, return error
            return jsonify({"error": "Certificate not found"}), 404
            
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route("/api/certificates/stored/<patient_id>")
def get_stored_certificates_for_patient(patient_id):
    """Get stored certificates for a patient - endpoint expected by Vue app"""
    try:
        # Get actual stored certificates for this patient
        patient_certificates = []
        for cert_id, cert_data in stored_certificates.items():
            if cert_data.get("patientId") == patient_id:
                patient_certificates.append({
                    "id": cert_data["id"],
                    "patientId": cert_data["patientId"],
                    "type": "health_certificate",
                    "status": cert_data["status"],
                    "createdAt": cert_data["createdAt"],
                    "expiresAt": cert_data["expiresAt"],
                    "issuer": "Enhanced Health Authority",
                    "verificationUrl": cert_data["verificationUrl"]
                })
        
        return jsonify(patient_certificates)
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route("/api/sync/multi-provider", methods=["POST"])
def sync_multi_provider():
    """Sync data from multiple providers"""
    try:
        request_data = request.get_json()
        identifier_system = request_data.get("identifierSystem")
        identifier_value = request_data.get("identifierValue")
        
        # Get patient data from FHIR
        patient = fhir_client.get_patient(identifier_value)
        
        # Get clinical data
        conditions_bundle = fhir_client.get_patient_conditions(identifier_value)
        claims_bundle = fhir_client.get_patient_claims(identifier_value)
        
        # Prepare sync result
        sync_result = {
            "patient_info": {
                "name": _extract_name(patient) if patient else "Unknown",
                "gender": patient.get("gender", "unknown") if patient else "unknown",
                "birthDate": patient.get("birthDate", "") if patient else "",
                "address": _extract_address(patient) if patient else "",
                "phone": _extract_phone(patient) if patient else ""
            },
            "health_data": {
                "clinical": {
                    "conditions": len(conditions_bundle.get("entry", [])) if conditions_bundle else 0,
                    "medications": len(claims_bundle.get("entry", [])) if claims_bundle else 0
                }
            },
            "synced_at": datetime.now().isoformat(),
            "source": "FHIR Server"
        }
        
        return jsonify(sync_result)
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/health')
def health():
    """Health check"""
    try:
        # Test FHIR connectivity
        fhir_client.get_patients()
        return jsonify({
            "status": "healthy",
            "fhir_server": FHIR_BASE_URL,
            "timestamp": datetime.now().isoformat()
        })
    except Exception as e:
        return jsonify({
            "status": "unhealthy",
            "error": str(e),
            "timestamp": datetime.now().isoformat()
        }), 500

if __name__ == '__main__':
    print("Enhanced Vue International Patient Passport Backend Starting...")
    print(f"Connecting to FHIR server: {FHIR_BASE_URL}")
    print("Certificate management and clinical data will be available")
    print("Access at: http://localhost:5005")
    app.run(host='0.0.0.0', port=5005, debug=True)
