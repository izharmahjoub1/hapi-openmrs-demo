#!/usr/bin/env python3
"""
International Patient Passport App
Retrieves IPS (International Patient Summary) profiles from FHIR server
"""
import json
import requests
import sys
from datetime import datetime

class PatientPassportApp:
    def __init__(self, fhir_base_url):
        self.fhir_base_url = fhir_base_url.rstrip('/')
        
    def get_ips_profile(self, patient_id):
        """Get IPS profile for a patient"""
        try:
            # Get patient resource
            patient_url = f"{self.fhir_base_url}/Patient/{patient_id}"
            patient_response = requests.get(patient_url, timeout=30)
            patient_response.raise_for_status()
            patient = patient_response.json()
            
            # Get all conditions for the patient
            conditions_url = f"{self.fhir_base_url}/Condition?patient={patient_id}"
            conditions_response = requests.get(conditions_url, timeout=30)
            conditions_response.raise_for_status()
            conditions_bundle = conditions_response.json()
            
            # Get all medications for the patient
            medications_url = f"{self.fhir_base_url}/MedicationStatement?patient={patient_id}"
            medications_response = requests.get(medications_url, timeout=30)
            medications_response.raise_for_status()
            medications_bundle = medications_response.json()
            
            # Get all observations (vital signs, lab results) for the patient
            observations_url = f"{self.fhir_base_url}/Observation?patient={patient_id}"
            observations_response = requests.get(observations_url, timeout=30)
            observations_response.raise_for_status()
            observations_bundle = observations_response.json()
            
            # Get all claims for the patient
            claims_url = f"{self.fhir_base_url}/Claim?patient={patient_id}"
            claims_response = requests.get(claims_url, timeout=30)
            claims_response.raise_for_status()
            claims_bundle = claims_response.json()
            
            # Build IPS profile
            ips_profile = {
                "resourceType": "Composition",
                "id": f"ips-{patient_id}",
                "status": "final",
                "type": {
                    "coding": [
                        {
                            "system": "http://loinc.org",
                            "code": "60591-5",
                            "display": "Patient summary Document"
                        }
                    ]
                },
                "subject": {
                    "reference": f"Patient/{patient_id}",
                    "display": self._get_patient_display_name(patient)
                },
                "date": datetime.now().isoformat(),
                "title": "International Patient Summary",
                "section": [
                    self._build_patient_section(patient),
                    self._build_conditions_section(conditions_bundle, claims_bundle),
                    self._build_medications_section(medications_bundle, claims_bundle),
                    self._build_observations_section(observations_bundle),
                    self._build_claims_section(claims_bundle)
                ]
            }
            
            return ips_profile
            
        except requests.exceptions.RequestException as e:
            print(f"Error retrieving IPS profile: {e}", file=sys.stderr)
            return None
    
    def _get_patient_display_name(self, patient):
        """Extract patient display name"""
        name = patient.get("name", [{}])[0]
        given = " ".join(name.get("given", []))
        family = name.get("family", "")
        return f"{given} {family}".strip()
    
    def _build_patient_section(self, patient):
        """Build patient demographic section"""
        return {
            "title": "Patient Demographics",
            "code": {
                "coding": [
                    {
                        "system": "http://loinc.org",
                        "code": "56445-0",
                        "display": "Medical record number"
                    }
                ]
            },
            "text": {
                "status": "generated",
                "div": f"<div>Name: {self._get_patient_display_name(patient)}<br/>"
                       f"DOB: {patient.get('birthDate', 'N/A')}<br/>"
                       f"Gender: {patient.get('gender', 'N/A')}<br/>"
                       f"Patient ID: {patient.get('id', 'N/A')}</div>"
            },
            "entry": [
                {
                    "reference": f"Patient/{patient.get('id')}"
                }
            ]
        }
    
    def _build_conditions_section(self, conditions_bundle, claims_bundle):
        """Build conditions section from both conditions and claim diagnoses"""
        conditions = conditions_bundle.get("entry", [])
        condition_list = []
        condition_refs = []
        
        # Add conditions from FHIR Condition resources
        for entry in conditions:
            condition = entry.get("resource", {})
            condition_refs.append({"reference": f"Condition/{condition.get('id')}"})
            
            code = condition.get("code", {}).get("coding", [{}])[0]
            condition_list.append(f"• {code.get('display', 'Unknown condition')}")
        
        # Add conditions from claim diagnoses
        claims = claims_bundle.get("entry", [])
        claim_conditions = set()
        for entry in claims:
            claim = entry.get("resource", {})
            diagnoses = claim.get("diagnosis", [])
            for diag in diagnoses:
                code_concept = diag.get("diagnosisCodeableConcept", {})
                coding = code_concept.get("coding", [{}])[0] if code_concept.get("coding") else {}
                if coding.get("display"):
                    claim_conditions.add(coding.get("display"))
        
        # Add unique claim conditions
        for condition in claim_conditions:
            condition_list.append(f"• {condition} (from claims)")
        
        return {
            "title": "Medical Conditions",
            "code": {
                "coding": [
                    {
                        "system": "http://loinc.org",
                        "code": "11450-4",
                        "display": "Problem list"
                    }
                ]
            },
            "text": {
                "status": "generated",
                "div": f"<div>{'<br/>'.join(condition_list) if condition_list else 'No conditions recorded'}</div>"
            },
            "entry": condition_refs
        }
    
    def _build_medications_section(self, medications_bundle, claims_bundle):
        """Build medications section from both medication statements and claim items"""
        medications = medications_bundle.get("entry", [])
        med_list = []
        med_refs = []
        
        # Add medications from FHIR MedicationStatement resources
        for entry in medications:
            med = entry.get("resource", {})
            med_refs.append({"reference": f"MedicationStatement/{med.get('id')}"})
            
            medication = med.get("medicationCodeableConcept", {}).get("coding", [{}])[0]
            med_list.append(f"• {medication.get('display', 'Unknown medication')}")
        
        # Add medications from claim items (prescriptions)
        claims = claims_bundle.get("entry", [])
        claim_medications = set()
        for entry in claims:
            claim = entry.get("resource", {})
            items = claim.get("item", [])
            for item in items:
                service = item.get("productOrService", {})
                coding = service.get("coding", [{}])[0] if service.get("coding") else {}
                if coding.get("display") and any(med_keyword in coding.get("display", "").lower() 
                    for med_keyword in ["mg", "tablet", "capsule", "oral", "injection", "cream"]):
                    quantity = item.get("quantity", {}).get("value", 1)
                    unit = item.get("quantity", {}).get("unit", "")
                    claim_medications.add(f"{coding.get('display')} ({quantity} {unit})")
        
        # Add unique claim medications
        for medication in claim_medications:
            med_list.append(f"• {medication} (prescribed)")
        
        return {
            "title": "Current Medications",
            "code": {
                "coding": [
                    {
                        "system": "http://loinc.org",
                        "code": "10160-0",
                        "display": "History of medication use"
                    }
                ]
            },
            "text": {
                "status": "generated",
                "div": f"<div>{'<br/>'.join(med_list) if med_list else 'No medications recorded'}</div>"
            },
            "entry": med_refs
        }
    
    def _build_observations_section(self, observations_bundle):
        """Build observations section"""
        observations = observations_bundle.get("entry", [])
        obs_list = []
        obs_refs = []
        
        for entry in observations:
            obs = entry.get("resource", {})
            obs_refs.append({"reference": f"Observation/{obs.get('id')}"})
            
            code = obs.get("code", {}).get("coding", [{}])[0]
            value = obs.get("valueQuantity", {}).get("value", "N/A")
            unit = obs.get("valueQuantity", {}).get("unit", "")
            obs_list.append(f"• {code.get('display', 'Unknown observation')}: {value} {unit}")
        
        return {
            "title": "Observations & Vital Signs",
            "code": {
                "coding": [
                    {
                        "system": "http://loinc.org",
                        "code": "8716-3",
                        "display": "Vital signs"
                    }
                ]
            },
            "text": {
                "status": "generated",
                "div": f"<div>{'<br/>'.join(obs_list) if obs_list else 'No observations recorded'}</div>"
            },
            "entry": obs_refs
        }
    
    def _build_claims_section(self, claims_bundle):
        """Build claims section"""
        claims = claims_bundle.get("entry", [])
        claims_list = []
        claims_refs = []
        
        for entry in claims:
            claim = entry.get("resource", {})
            claims_refs.append({"reference": f"Claim/{claim.get('id')}"})
            
            total = claim.get("total", {}).get("value", 0)
            currency = claim.get("total", {}).get("currency", "USD")
            created = claim.get("created", "N/A")
            claims_list.append(f"• Claim {claim.get('id')}: ${total} {currency} ({created})")
        
        return {
            "title": "Insurance Claims",
            "code": {
                "coding": [
                    {
                        "system": "http://loinc.org",
                        "code": "11496-7",
                        "display": "Insurance information"
                    }
                ]
            },
            "text": {
                "status": "generated",
                "div": f"<div>{'<br/>'.join(claims_list) if claims_list else 'No claims recorded'}</div>"
            },
            "entry": claims_refs
        }

def main():
    if len(sys.argv) != 2:
        print("Usage: python3 patient_passport_app.py <patient_id>", file=sys.stderr)
        print("Example: python3 patient_passport_app.py 6", file=sys.stderr)
        sys.exit(1)
    
    patient_id = sys.argv[1]
    fhir_base = "http://localhost:8082/fhir"
    
    print(f"Generating IPS profile for patient {patient_id}...")
    
    app = PatientPassportApp(fhir_base)
    ips_profile = app.get_ips_profile(patient_id)
    
    if ips_profile:
        print("✓ IPS profile generated successfully")
        print(json.dumps(ips_profile, indent=2))
        
        # Save to file
        filename = f"ips_profile_patient_{patient_id}.json"
        with open(filename, 'w') as f:
            json.dump(ips_profile, f, indent=2)
        print(f"\nIPS profile saved to: {filename}")
    else:
        print("✗ Failed to generate IPS profile", file=sys.stderr)
        sys.exit(1)

if __name__ == "__main__":
    main()
