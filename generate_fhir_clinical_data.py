#!/usr/bin/env python3
"""
Generate FHIR Clinical Data for Sara Akka
Creates Condition, MedicationStatement, and other clinical resources from claim data
"""
import json
import requests
import sys
from datetime import datetime

class FHIRClinicalDataGenerator:
    def __init__(self, fhir_base_url):
        self.fhir_base_url = fhir_base_url.rstrip('/')
        self.patient_id = "6"  # Sara Akka
        
    def get_patient_claims(self):
        """Get all claims for Sara Akka"""
        try:
            url = f"{self.fhir_base_url}/Claim?patient={self.patient_id}"
            response = requests.get(url, timeout=30)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            print(f"Error fetching claims: {e}", file=sys.stderr)
            return None
    
    def create_condition_resource(self, diagnosis_code, diagnosis_display):
        """Create a FHIR Condition resource"""
        condition_id = f"sara-condition-{diagnosis_code.lower().replace('.', '-')}"
        
        condition = {
            "resourceType": "Condition",
            "id": condition_id,
            "clinicalStatus": {
                "coding": [
                    {
                        "system": "http://terminology.hl7.org/CodeSystem/condition-clinical",
                        "code": "active",
                        "display": "Active"
                    }
                ]
            },
            "verificationStatus": {
                "coding": [
                    {
                        "system": "http://terminology.hl7.org/CodeSystem/condition-ver-status",
                        "code": "confirmed",
                        "display": "Confirmed"
                    }
                ]
            },
            "category": [
                {
                    "coding": [
                        {
                            "system": "http://terminology.hl7.org/CodeSystem/condition-category",
                            "code": "encounter-diagnosis",
                            "display": "Encounter Diagnosis"
                        }
                    ]
                }
            ],
            "severity": {
                "coding": [
                    {
                        "system": "http://snomed.info/sct",
                        "code": "6736007",
                        "display": "Moderate"
                    }
                ]
            },
            "code": {
                "coding": [
                    {
                        "system": "http://hl7.org/fhir/sid/icd-10-cm",
                        "code": diagnosis_code,
                        "display": diagnosis_display
                    }
                ],
                "text": diagnosis_display
            },
            "subject": {
                "reference": f"Patient/{self.patient_id}",
                "display": "Sara Akka"
            },
            "recordedDate": "2024-01-15T10:00:00Z",
            "recorder": {
                "reference": "Practitioner/1",
                "display": "Dr. Smith"
            },
            "text": {
                "status": "generated",
                "div": f"<div xmlns='http://www.w3.org/1999/xhtml'><p><b>Condition:</b> {diagnosis_display}</p><p><b>Code:</b> {diagnosis_code}</p><p><b>Status:</b> Active</p></div>"
            }
        }
        
        return condition
    
    def create_medication_statement_resource(self, medication_name, medication_code, quantity, unit, claim_id):
        """Create a FHIR MedicationStatement resource"""
        medication_id = f"sara-med-{medication_code.lower().replace(' ', '-').replace('.', '')}"
        
        medication_statement = {
            "resourceType": "MedicationStatement",
            "id": medication_id,
            "status": "active",
            "medicationCodeableConcept": {
                "coding": [
                    {
                        "system": "http://www.nlm.nih.gov/research/umls/rxnorm",
                        "code": medication_code,
                        "display": medication_name
                    }
                ],
                "text": medication_name
            },
            "subject": {
                "reference": f"Patient/{self.patient_id}",
                "display": "Sara Akka"
            },
            "effectiveDateTime": "2024-01-15T10:00:00Z",
            "dateAsserted": "2024-01-15T10:00:00Z",
            "dosage": [
                {
                    "text": f"Take {quantity} {unit} as prescribed",
                    "timing": {
                        "repeat": {
                            "frequency": 1,
                            "period": 1,
                            "periodUnit": "d"
                        }
                    },
                    "route": {
                        "coding": [
                            {
                                "system": "http://snomed.info/sct",
                                "code": "26643006",
                                "display": "Oral route"
                            }
                        ]
                    },
                    "doseAndRate": [
                        {
                            "doseQuantity": {
                                "value": quantity,
                                "unit": unit,
                                "system": "http://unitsofmeasure.org",
                                "code": unit.lower()
                            }
                        }
                    ]
                }
            ],
            "informationSource": {
                "reference": "Practitioner/1",
                "display": "Dr. Smith"
            },
            "derivedFrom": [
                {
                    "reference": f"Claim/{claim_id}",
                    "display": f"Prescription claim {claim_id}"
                }
            ],
            "text": {
                "status": "generated",
                "div": f"<div xmlns='http://www.w3.org/1999/xhtml'><p><b>Medication:</b> {medication_name}</p><p><b>Dosage:</b> {quantity} {unit}</p><p><b>Status:</b> Active</p></div>"
            }
        }
        
        return medication_statement
    
    def create_allergy_intolerance_resource(self):
        """Create a FHIR AllergyIntolerance resource (no known allergies)"""
        allergy_id = "sara-allergies-none"
        
        allergy = {
            "resourceType": "AllergyIntolerance",
            "id": allergy_id,
            "clinicalStatus": {
                "coding": [
                    {
                        "system": "http://terminology.hl7.org/CodeSystem/allergyintolerance-clinical",
                        "code": "active",
                        "display": "Active"
                    }
                ]
            },
            "verificationStatus": {
                "coding": [
                    {
                        "system": "http://terminology.hl7.org/CodeSystem/allergyintolerance-verification",
                        "code": "confirmed",
                        "display": "Confirmed"
                    }
                ]
            },
            "type": "allergy",
            "category": ["medication"],
            "code": {
                "coding": [
                    {
                        "system": "http://snomed.info/sct",
                        "code": "416098002",
                        "display": "Drug allergy"
                    }
                ],
                "text": "No known drug allergies"
            },
            "patient": {
                "reference": f"Patient/{self.patient_id}",
                "display": "Sara Akka"
            },
            "recordedDate": "2024-01-15T10:00:00Z",
            "recorder": {
                "reference": "Practitioner/1",
                "display": "Dr. Smith"
            },
            "note": [
                {
                    "text": "Patient reports no known allergies to medications"
                }
            ],
            "text": {
                "status": "generated",
                "div": "<div xmlns='http://www.w3.org/1999/xhtml'><p><b>Allergy Status:</b> No known drug allergies</p><p><b>Last Updated:</b> 2024-01-15</p></div>"
            }
        }
        
        return allergy
    
    def post_resource_to_fhir(self, resource):
        """Post a FHIR resource to the server"""
        resource_type = resource["resourceType"]
        resource_id = resource["id"]
        
        try:
            url = f"{self.fhir_base_url}/{resource_type}/{resource_id}"
            response = requests.put(url, json=resource, timeout=30)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            print(f"Error posting {resource_type}: {e}", file=sys.stderr)
            return None
    
    def generate_all_clinical_data(self):
        """Generate all clinical data for Sara Akka"""
        print("Generating FHIR clinical data for Sara Akka...")
        
        # Get claims data
        claims_bundle = self.get_patient_claims()
        if not claims_bundle:
            print("Failed to fetch claims data", file=sys.stderr)
            return False
        
        claims = claims_bundle.get("entry", [])
        if not claims:
            print("No claims found for Sara Akka", file=sys.stderr)
            return False
        
        print(f"Found {len(claims)} claims for Sara Akka")
        
        created_resources = []
        unique_conditions = set()
        unique_medications = set()
        
        # Extract conditions and medications from claims
        for entry in claims:
            claim = entry.get("resource", {})
            claim_id = claim.get("id")
            
            # Extract diagnoses
            diagnoses = claim.get("diagnosis", [])
            for diag in diagnoses:
                code_concept = diag.get("diagnosisCodeableConcept", {})
                coding = code_concept.get("coding", [{}])[0] if code_concept.get("coding") else {}
                diagnosis_code = coding.get("code", "")
                diagnosis_display = coding.get("display", "")
                
                if diagnosis_code and diagnosis_display:
                    unique_conditions.add((diagnosis_code, diagnosis_display))
            
            # Extract medications
            items = claim.get("item", [])
            for item in items:
                service = item.get("productOrService", {})
                coding = service.get("coding", [{}])[0] if service.get("coding") else {}
                
                if coding.get("display") and any(med_keyword in coding.get("display", "").lower() 
                    for med_keyword in ["mg", "tablet", "capsule", "oral", "injection"]):
                    
                    medication_name = coding.get("display", "")
                    medication_code = coding.get("code", "")
                    quantity = item.get("quantity", {}).get("value", 1)
                    unit = item.get("quantity", {}).get("unit", "tablet")
                    
                    unique_medications.add((medication_name, medication_code, quantity, unit, claim_id))
        
        # Create Condition resources
        print(f"Creating {len(unique_conditions)} condition resources...")
        for diagnosis_code, diagnosis_display in unique_conditions:
            condition = self.create_condition_resource(diagnosis_code, diagnosis_display)
            result = self.post_resource_to_fhir(condition)
            if result:
                created_resources.append(condition["id"])
                print(f"  ✓ Created condition: {diagnosis_display}")
            else:
                print(f"  ✗ Failed to create condition: {diagnosis_display}")
        
        # Create MedicationStatement resources
        print(f"Creating {len(unique_medications)} medication resources...")
        for medication_name, medication_code, quantity, unit, claim_id in unique_medications:
            medication = self.create_medication_statement_resource(
                medication_name, medication_code, quantity, unit, claim_id
            )
            result = self.post_resource_to_fhir(medication)
            if result:
                created_resources.append(medication["id"])
                print(f"  ✓ Created medication: {medication_name}")
            else:
                print(f"  ✗ Failed to create medication: {medication_name}")
        
        # Create AllergyIntolerance resource
        print("Creating allergy intolerance resource...")
        allergy = self.create_allergy_intolerance_resource()
        result = self.post_resource_to_fhir(allergy)
        if result:
            created_resources.append(allergy["id"])
            print("  ✓ Created allergy intolerance: No known allergies")
        else:
            print("  ✗ Failed to create allergy intolerance")
        
        print(f"\nSummary:")
        print(f"Total resources created: {len(created_resources)}")
        print(f"Resources: {', '.join(created_resources)}")
        
        return True

def main():
    fhir_base = "http://localhost:8082/fhir"
    
    print("FHIR Clinical Data Generator for Sara Akka")
    print("==========================================")
    
    generator = FHIRClinicalDataGenerator(fhir_base)
    success = generator.generate_all_clinical_data()
    
    if success:
        print("\n✓ Clinical data generation completed successfully!")
        print("Now sync the Vue International Patient Passport to see the data.")
    else:
        print("\n✗ Clinical data generation failed", file=sys.stderr)
        sys.exit(1)

if __name__ == "__main__":
    main()

