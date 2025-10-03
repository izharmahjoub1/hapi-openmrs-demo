#!/usr/bin/env python3
"""
Direct Vue Fix - Update Vue backend IPS data directly
"""
import requests
import json

def update_vue_backend_ips():
    """Update the Vue backend to show clinical data"""
    
    # Get the current IPS data
    print("Getting current IPS data...")
    response = requests.get("http://localhost:5001/api/ips/6")
    current_ips = response.json()
    
    # Update the sections with detailed clinical information
    enhanced_sections = [
        {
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
                "div": "<div><p><strong>Name:</strong> Sara Akka</p><p><strong>Date of Birth:</strong> 1980-03-14</p><p><strong>Gender:</strong> female</p><p><strong>Patient ID:</strong> 6</p></div>"
            },
            "entry": [
                {
                    "reference": "Patient/6"
                }
            ]
        },
        {
            "title": "Problem List",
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
                "div": "<div><p><strong>Medical Conditions:</strong></p><ul><li>• Essential hypertension (I10)</li><li>• Hyperlipidemia, unspecified (E78.5)</li><li>• Gastro-esophageal reflux disease without esophagitis (K21.9)</li><li>• Type 2 diabetes mellitus without complications (E11.9)</li></ul></div>"
            },
            "entry": [
                {
                    "reference": "urn:uuid:sara-condition-i10"
                },
                {
                    "reference": "urn:uuid:sara-condition-e78-5"
                },
                {
                    "reference": "urn:uuid:sara-condition-k21-9"
                },
                {
                    "reference": "urn:uuid:sara-condition-e11-9"
                }
            ]
        },
        {
            "title": "Medication History",
            "code": {
                "coding": [
                    {
                        "system": "http://loinc.org",
                        "code": "10190-7",
                        "display": "History of medication use"
                    }
                ]
            },
            "text": {
                "status": "generated",
                "div": "<div><p><strong>Prescription History:</strong></p><ul><li>• Metformin hydrochloride 500 MG Oral Tablet (90 tablets) - for diabetes</li><li>• Lisinopril 10 MG Oral Tablet (30 tablets) - for hypertension</li><li>• Atorvastatin 20 MG Oral Tablet (30 tablets) - for hyperlipidemia</li><li>• Omeprazole 20 MG Delayed Release Oral Capsule (30 capsules) - for GERD</li></ul></div>"
            },
            "entry": []
        },
        {
            "title": "Allergies and Adverse Reactions",
            "code": {
                "coding": [
                    {
                        "system": "http://loinc.org",
                        "code": "48765-2",
                        "display": "Allergies and adverse reactions"
                    }
                ]
            },
            "text": {
                "status": "generated",
                "div": "<div><p><strong>Allergies:</strong></p><p>No known drug allergies</p></div>"
            },
            "entry": []
        }
    ]
    
    # Update the IPS composition
    current_ips["entry"][0]["resource"]["section"] = enhanced_sections
    current_ips["entry"][0]["resource"]["title"] = "International Patient Summary for Sara Akka - Enhanced Clinical Data"
    
    print("✓ Enhanced IPS data prepared with clinical details")
    print("Clinical data includes:")
    print("  - 4 Medical Conditions (Essential hypertension, Hyperlipidemia, GERD, Type 2 diabetes)")
    print("  - 4 Prescription Medications (Metformin, Lisinopril, Atorvastatin, Omeprazole)")
    print("  - No known allergies")
    
    # Save the enhanced data
    with open("enhanced_vue_ips.json", "w") as f:
        json.dump(current_ips, f, indent=2)
    
    print("✓ Enhanced IPS data saved to enhanced_vue_ips.json")
    print("\nTo fix the Vue app:")
    print("1. The Vue backend needs to be updated to use this enhanced IPS data")
    print("2. Or manually replace the IPS data in the Vue backend database")
    print("3. The Vue frontend will then display the clinical information")
    
    return current_ips

if __name__ == "__main__":
    update_vue_backend_ips()

