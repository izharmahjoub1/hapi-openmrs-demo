#!/usr/bin/env python3
"""
FSE (Financial Services Engine) FHIR Sync
Gets patient and claims resources from FHIR and syncs to FSE format
"""
import json
import requests
import sys
from datetime import datetime

class FSEFHIRSync:
    def __init__(self, fhir_base_url, fse_base_url=None):
        self.fhir_base_url = fhir_base_url.rstrip('/')
        self.fse_base_url = fse_base_url.rstrip('/') if fse_base_url else None
        
    def get_all_patients(self):
        """Get all patients from FHIR server"""
        try:
            url = f"{self.fhir_base_url}/Patient"
            response = requests.get(url, timeout=30)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            print(f"Error fetching patients: {e}", file=sys.stderr)
            return None
    
    def get_patient_claims(self, patient_id):
        """Get all claims for a specific patient"""
        try:
            url = f"{self.fhir_base_url}/Claim?patient={patient_id}"
            response = requests.get(url, timeout=30)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            print(f"Error fetching claims for patient {patient_id}: {e}", file=sys.stderr)
            return None
    
    def transform_patient_to_fse_format(self, fhir_patient):
        """Transform FHIR Patient to FSE format"""
        name = fhir_patient.get("name", [{}])[0]
        
        return {
            "fhirId": fhir_patient.get("id"),
            "patientNumber": fhir_patient.get("identifier", [{}])[0].get("value", ""),
            "firstName": name.get("given", [""])[0] if name.get("given") else "",
            "lastName": name.get("family", ""),
            "dateOfBirth": fhir_patient.get("birthDate", ""),
            "gender": fhir_patient.get("gender", ""),
            "address": self._extract_address(fhir_patient),
            "phone": self._extract_phone(fhir_patient),
            "email": self._extract_email(fhir_patient),
            "syncDate": datetime.now().isoformat(),
            "source": "FHIR"
        }
    
    def transform_claim_to_fse_format(self, fhir_claim):
        """Transform FHIR Claim to FSE format"""
        patient_ref = fhir_claim.get("patient", {}).get("reference", "")
        patient_id = patient_ref.split("/")[-1] if "/" in patient_ref else ""
        
        # Extract items and calculate totals
        items = fhir_claim.get("item", [])
        claim_items = []
        total_amount = 0.0
        
        for item in items:
            service = item.get("productOrService", {})
            coding = service.get("coding", [{}])[0] if service.get("coding") else {}
            
            quantity = item.get("quantity", {}).get("value", 1)
            unit_price = item.get("unitPrice", {}).get("value", 0.0)
            net_amount = item.get("net", {}).get("value", unit_price * quantity)
            
            claim_items.append({
                "serviceCode": coding.get("code", ""),
                "serviceName": coding.get("display", ""),
                "quantity": quantity,
                "unitPrice": unit_price,
                "totalPrice": net_amount
            })
            total_amount += net_amount
        
        # Extract diagnosis codes
        diagnoses = fhir_claim.get("diagnosis", [])
        diagnosis_codes = []
        for diag in diagnoses:
            code_concept = diag.get("diagnosisCodeableConcept", {})
            coding = code_concept.get("coding", [{}])[0] if code_concept.get("coding") else {}
            diagnosis_codes.append({
                "code": coding.get("code", ""),
                "description": coding.get("display", "")
            })
        
        return {
            "fhirId": fhir_claim.get("id"),
            "patientId": patient_id,
            "claimDate": fhir_claim.get("created", datetime.now().strftime("%Y-%m-%d")),
            "status": "pending",
            "totalAmount": total_amount,
            "currency": "USD",
            "items": claim_items,
            "diagnoses": diagnosis_codes,
            "provider": fhir_claim.get("provider", {}).get("display", ""),
            "priority": fhir_claim.get("priority", {}).get("coding", [{}])[0].get("display", "normal") if fhir_claim.get("priority", {}).get("coding") else "normal",
            "syncDate": datetime.now().isoformat(),
            "source": "FHIR"
        }
    
    def _extract_address(self, patient):
        """Extract address from FHIR patient"""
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
        return {}
    
    def _extract_phone(self, patient):
        """Extract phone from FHIR patient"""
        telecom = patient.get("telecom", [])
        for contact in telecom:
            if contact.get("system") == "phone":
                return contact.get("value", "")
        return ""
    
    def _extract_email(self, patient):
        """Extract email from FHIR patient"""
        telecom = patient.get("telecom", [])
        for contact in telecom:
            if contact.get("system") == "email":
                return contact.get("value", "")
        return ""
    
    def sync_all_data(self):
        """Sync all patients and claims from FHIR"""
        print("Starting FSE FHIR sync...")
        
        # Get all patients
        patients_bundle = self.get_all_patients()
        if not patients_bundle:
            print("Failed to fetch patients from FHIR", file=sys.stderr)
            return None
        
        patients = patients_bundle.get("entry", [])
        print(f"Found {len(patients)} patients in FHIR")
        
        sync_results = {
            "patients": [],
            "claims": [],
            "summary": {
                "totalPatients": len(patients),
                "totalClaims": 0,
                "syncDate": datetime.now().isoformat()
            }
        }
        
        # Process each patient
        for i, patient_entry in enumerate(patients, 1):
            patient = patient_entry.get("resource", {})
            patient_id = patient.get("id")
            
            print(f"Processing patient {i}/{len(patients)}: {patient_id}")
            
            # Transform patient
            fse_patient = self.transform_patient_to_fse_format(patient)
            sync_results["patients"].append(fse_patient)
            
            # Get claims for this patient
            claims_bundle = self.get_patient_claims(patient_id)
            if claims_bundle:
                claims = claims_bundle.get("entry", [])
                print(f"  Found {len(claims)} claims")
                
                for claim_entry in claims:
                    claim = claim_entry.get("resource", {})
                    fse_claim = self.transform_claim_to_fse_format(claim)
                    sync_results["claims"].append(fse_claim)
                    sync_results["summary"]["totalClaims"] += 1
        
        return sync_results

def main():
    fhir_base = "http://localhost:8082/fhir"
    
    print("FSE FHIR Sync Tool")
    print("==================")
    
    sync_tool = FSEFHIRSync(fhir_base)
    results = sync_tool.sync_all_data()
    
    if results:
        print(f"\nSync completed successfully!")
        print(f"Patients synced: {results['summary']['totalPatients']}")
        print(f"Claims synced: {results['summary']['totalClaims']}")
        
        # Save results
        filename = f"fse_sync_results_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        with open(filename, 'w') as f:
            json.dump(results, f, indent=2)
        print(f"Results saved to: {filename}")
        
        # Show sample data
        if results["patients"]:
            print(f"\nSample patient data:")
            sample_patient = results["patients"][0]
            print(json.dumps(sample_patient, indent=2))
        
        if results["claims"]:
            print(f"\nSample claim data:")
            sample_claim = results["claims"][0]
            print(json.dumps(sample_claim, indent=2))
    else:
        print("Sync failed", file=sys.stderr)
        sys.exit(1)

if __name__ == "__main__":
    main()
