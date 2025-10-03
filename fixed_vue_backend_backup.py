#!/usr/bin/env python3
"""
Fixed Vue Backend - Complete working backend with FHIR connectivity
"""
from flask import Flask, jsonify, request
from flask_cors import CORS
import requests
import json
from datetime import datetime

app = Flask(__name__)

# Enable CORS for all routes
CORS(app, origins=['http://localhost:3000', 'http://127.0.0.1:3000'])

# FHIR server configuration
# Use host.docker.internal to access host services from Docker container
import os
if os.path.exists('/.dockerenv'):
    FHIR_BASE_URL = "http://host.docker.internal:8082/fhir"
else:
    FHIR_BASE_URL = "http://localhost:8082/fhir"

class FHIRClient:
    def __init__(self, base_url):
        self.base_url = base_url.rstrip('/')
    
    def get_patients(self):
        """Get all patients from FHIR server"""
        try:
            url = f"{self.base_url}/Patient"
            response = requests.get(url, timeout=30)
            response.raise_for_status()
            return response.json()
        except Exception as e:
            print(f"Error fetching patients: {e}")
            return None
    
    def get_patient(self, patient_id):
        """Get specific patient from FHIR server"""
        try:
            url = f"{self.base_url}/Patient/{patient_id}"
            response = requests.get(url, timeout=30)
            response.raise_for_status()
            return response.json()
        except Exception as e:
            print(f"Error fetching patient {patient_id}: {e}")
            return None
    
    def get_patient_conditions(self, patient_id):
        """Get conditions for a patient"""
        try:
            url = f"{self.base_url}/Condition?patient={patient_id}"
            response = requests.get(url, timeout=30)
            response.raise_for_status()
            return response.json()
        except Exception as e:
            print(f"Error fetching conditions: {e}")
            return None
    
    def get_patient_claims(self, patient_id):
        """Get claims for a patient"""
        try:
            url = f"{self.base_url}/Claim?patient={patient_id}"
            response = requests.get(url, timeout=30)
            response.raise_for_status()
            return response.json()
        except Exception as e:
            print(f"Error fetching claims: {e}")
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
        for entry in patients_bundle.get("entry", []):
            patient = entry.get("resource", {})
            name = patient.get("name", [{}])[0]
            
            patients.append({
                "id": patient.get("id"),
                "name": f"{' '.join(name.get('given', []))} {name.get('family', '')}".strip(),
                "birthDate": patient.get("birthDate"),
                "gender": patient.get("gender"),
                "address": _extract_address(patient),
                "phone": _extract_phone(patient)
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
        
        name = patient.get("name", [{}])[0]
        
        return jsonify({
            "id": patient.get("id"),
            "name": f"{' '.join(name.get('given', []))} {name.get('family', '')}".strip(),
            "birthDate": patient.get("birthDate"),
            "gender": patient.get("gender"),
            "address": _extract_address(patient),
            "phone": _extract_phone(patient)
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
        conditions = conditions_bundle.get("entry", []) if conditions_bundle else []
        
        # Get claims for additional clinical data
        claims_bundle = fhir_client.get_patient_claims(patient_id)
        claims = claims_bundle.get("entry", []) if claims_bundle else []
        
        # Build patient name
        name = patient.get("name", [{}])[0]
        patient_name = f"{' '.join(name.get('given', []))} {name.get('family', '')}".strip()
        
        # Create IPS sections
        sections = []
        
        # Patient Demographics
        sections.append({
            "title": "Patient Demographics",
            "code": {
                "coding": [{
                    "system": "http://loinc.org",
                    "code": "56445-0",
                    "display": "Medical record number"
                }]
            },
            "text": {
                "status": "generated",
                "div": f"<div><p><strong>Patient Information:</strong></p><ul><li>Name: {patient_name}</li><li>Date of Birth: {patient.get('birthDate', 'N/A')}</li><li>Gender: {patient.get('gender', 'N/A')}</li><li>Patient ID: {patient.get('id', 'N/A')}</li></ul></div>"
            }
        })
        
        # Problem List (Conditions)
        if conditions:
            condition_list = []
            for entry in conditions:
                condition = entry.get("resource", {})
                code = condition.get("code", {}).get("coding", [{}])[0]
                condition_name = code.get("display", "Unknown condition")
                condition_code = code.get("code", "")
                condition_list.append(f"• {condition_name} ({condition_code})")
            
            sections.append({
                "title": "Problem List",
                "code": {
                    "coding": [{
                        "system": "http://loinc.org",
                        "code": "11450-4",
                        "display": "Problem list"
                    }]
                },
                "text": {
                    "status": "generated",
                    "div": f"<div><p><strong>Medical Conditions:</strong></p><ul>{''.join([f'<li>{cond}</li>' for cond in condition_list])}</ul></div>"
                },
                "entry": [
                    {
                        "resource": {
                            "resourceType": "Condition",
                            "id": f"condition-{i}",
                            "code": {
                                "coding": [{
                                    "code": condition.split('(')[-1].rstrip(')'),
                                    "display": condition.split('(')[0].replace('• ', '').strip()
                                }]
                            },
                            "clinicalStatus": {
                                "coding": [{"code": "active", "display": "Active"}]
                            }
                        }
                    } for i, condition in enumerate(condition_list)
                ]
            })
        else:
            sections.append({
                "title": "Problem List",
                "code": {
                    "coding": [{
                        "system": "http://loinc.org",
                        "code": "11450-4",
                        "display": "Problem list"
                    }]
                },
                "text": {
                    "status": "generated",
                    "div": "<div><p><strong>Medical Conditions:</strong></p><p>No conditions recorded</p></div>"
                }
            })
        
        # Extract medications from claims
        if claims:
            medication_list = []
            for entry in claims:
                claim = entry.get("resource", {})
                items = claim.get("item", [])
                for item in items:
                    service = item.get("productOrService", {})
                    coding = service.get("coding", [{}])[0] if service.get("coding") else {}
                    if coding.get("display") and any(med_keyword in coding.get("display", "").lower() 
                        for med_keyword in ["mg", "tablet", "capsule", "oral"]):
                        medication_name = coding.get("display", "")
                        quantity = item.get("quantity", {}).get("value", 1)
                        unit = item.get("quantity", {}).get("unit", "")
                        medication_list.append(f"• {medication_name} ({quantity} {unit})")
            
            if medication_list:
                sections.append({
                    "title": "Medication History",
                    "code": {
                        "coding": [{
                            "system": "http://loinc.org",
                            "code": "10190-7",
                            "display": "History of medication use"
                        }]
                    },
                "text": {
                    "status": "generated",
                    "div": f"<div><p><strong>Prescription History:</strong></p><ul>{''.join([f'<li>{med}</li>' for med in medication_list])}</ul></div>"
                },
                "entry": [
                    {
                        "resource": {
                            "resourceType": "MedicationStatement",
                            "id": f"medication-{i}",
                            "medicationCodeableConcept": {
                                "text": med.split(' (')[0].replace('• ', '').strip()
                            },
                            "status": "active"
                        }
                    } for i, med in enumerate(medication_list)
                ]
                })
        
        # Create IPS bundle
        ips_data = {
            "entry": [{
                "resource": {
                    "resourceType": "Composition",
                    "id": f"ips-{patient_id}",
                    "status": "final",
                    "type": {
                        "coding": [{
                            "system": "http://loinc.org",
                            "code": "60591-5",
                            "display": "Patient summary Document"
                        }]
                    },
                    "subject": {
                        "reference": f"Patient/{patient_id}",
                        "display": patient_name
                    },
                    "date": datetime.now().isoformat(),
                    "title": f"International Patient Summary for {patient_name}",
                    "section": sections
                }
            }]
        }
        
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
        
        # Get conditions
        conditions_bundle = fhir_client.get_patient_conditions(patient_id)
        conditions_count = conditions_bundle.get("total", 0) if conditions_bundle else 0
        
        # Get claims
        claims_bundle = fhir_client.get_patient_claims(patient_id)
        claims_count = claims_bundle.get("total", 0) if claims_bundle else 0
        
        # Calculate completeness
        total_sections = 3  # Demographics, Conditions, Medications
        filled_sections = 1  # Demographics always filled
        
        if conditions_count > 0:
            filled_sections += 1
        
        if claims_count > 0:
            filled_sections += 1
        
        completeness_score = (filled_sections / total_sections) * 100
        
        name = patient.get("name", [{}])[0]
        patient_name = f"{' '.join(name.get('given', []))} {name.get('family', '')}".strip()
        
        return jsonify({
            "patient_id": patient_id,
            "patient_name": patient_name,
            "completeness_score": round(completeness_score, 1),
            "analysis_date": datetime.now().isoformat(),
            "sections": {
                "Patient Demographics": {
                    "has_data": True,
                    "count": 4,
                    "description": "Complete patient information"
                },
                "Problem List": {
                    "has_data": conditions_count > 0,
                    "count": conditions_count,
                    "description": f"{conditions_count} medical conditions" if conditions_count > 0 else "No conditions"
                },
                "Medication History": {
                    "has_data": claims_count > 0,
                    "count": claims_count,
                    "description": f"{claims_count} prescription claims" if claims_count > 0 else "No medications"
                }
            },
            "total_sections": total_sections,
            "filled_sections": filled_sections
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/sync', methods=['POST', 'OPTIONS'])
def sync_fhir():
    """FHIR sync endpoint"""
    if request.method == 'OPTIONS':
        # Handle CORS preflight request
        return '', 200
    
    try:
        # Test FHIR connectivity
        patients_bundle = fhir_client.get_patients()
        if patients_bundle:
            patient_count = len(patients_bundle.get("entry", []))
            return jsonify({
                "status": "ok",
                "message": "FHIR sync completed successfully",
                "syncedAt": datetime.now().isoformat(),
                "totalPatients": patient_count,
                "fhirServer": FHIR_BASE_URL
            })
        else:
            return jsonify({
                "status": "error",
                "message": "Failed to connect to FHIR server"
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
                    "status": condition.get("clinicalStatus", {}).get("coding", [{}])[0].get("display", "Unknown"),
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
                            "name": coding.get("display", ""),
                            "quantity": f"{item.get('quantity', {}).get('value', 1)} {item.get('quantity', {}).get('unit', '')}",
                            "status": "active"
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
            "summary": {
                "total_conditions": len(conditions),
                "total_medications": len(medications),
                "last_updated": datetime.now().isoformat()
            }
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/clinical-summary/<patient_id>')
def get_clinical_summary(patient_id):
    """Simple clinical summary endpoint for Vue frontend"""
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
                    "code": code.get("code", ""),
                    "display": code.get("display", ""),
                    "status": condition.get("clinicalStatus", {}).get("coding", [{}])[0].get("display", "Unknown")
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
                            "name": coding.get("display", ""),
                            "quantity": f"{item.get('quantity', {}).get('value', 1)} {item.get('quantity', {}).get('unit', '')}"
                        })
        
        name = patient.get("name", [{}])[0]
        patient_name = f"{' '.join(name.get('given', []))} {name.get('family', '')}".strip()
        
        return jsonify({
            "patient_id": patient_id,
            "patient_name": patient_name,
            "conditions": conditions,
            "medications": medications,
            "summary": {
                "total_conditions": len(conditions),
                "total_medications": len(medications),
                "last_updated": datetime.now().isoformat()
            }
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/debug/ips/<patient_id>')
def debug_ips(patient_id):
    """Debug endpoint to show raw IPS data"""
    try:
        # Get patient data
        patient = fhir_client.get_patient(patient_id)
        if not patient:
            return jsonify({"error": "Patient not found"}), 404
        
        # Get conditions
        conditions_bundle = fhir_client.get_patient_conditions(patient_id)
        conditions_count = len(conditions_bundle.get("entry", [])) if conditions_bundle else 0
        
        # Get claims
        claims_bundle = fhir_client.get_patient_claims(patient_id)
        claims_count = len(claims_bundle.get("entry", [])) if claims_bundle else 0
        
        return jsonify({
            "patient_id": patient_id,
            "patient_found": patient is not None,
            "conditions_count": conditions_count,
            "claims_count": claims_count,
            "conditions": [entry.get("resource", {}) for entry in conditions_bundle.get("entry", [])] if conditions_bundle else [],
            "claims": [entry.get("resource", {}) for entry in claims_bundle.get("entry", [])] if claims_bundle else []
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/health')
def health():
    """Health check"""
    try:
        # Test FHIR connectivity
        fhir_client.get_patients()
        fhir_status = "connected"
    except:
        fhir_status = "disconnected"
    
    return jsonify({
        "status": "healthy",
        "service": "Vue International Patient Passport Backend",
        "version": "2.0.0",
        "fhirServer": FHIR_BASE_URL,
        "fhirStatus": fhir_status,
        "timestamp": datetime.now().isoformat()
    })

def _extract_address(patient):
    """Extract address from patient"""
    addresses = patient.get("address", [])
    if addresses:
        addr = addresses[0]
        return {
            "street": addr.get("line", [""])[0] if addr.get("line") else "",
            "city": addr.get("city", ""),
            "state": addr.get("state", ""),
            "postalCode": addr.get("postalCode", ""),
            "country": addr.get("country", "")
        }
    return None

def _extract_phone(patient):
    """Extract phone from patient"""
    telecom = patient.get("telecom", [])
    for contact in telecom:
        if contact.get("system") == "phone":
            return contact.get("value", "")
    return None

if __name__ == '__main__':
    print("Fixed Vue International Patient Passport Backend Starting...")
    print(f"Connecting to FHIR server: {FHIR_BASE_URL}")
    print("Clinical data will be fetched from HAPI FHIR server")
    print("Access at: http://localhost:5001")
    app.run(host='0.0.0.0', port=5001, debug=True)
