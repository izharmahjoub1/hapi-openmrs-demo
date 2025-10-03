#!/usr/bin/env python3

import json
import requests
import time

FHIR_BASE_URL = "http://localhost:8082/fhir"

def post_resource(resource_type, data):
    """Post a single FHIR resource"""
    url = f"{FHIR_BASE_URL}/{resource_type}"
    try:
        response = requests.post(url, json=data, headers={'Content-Type': 'application/json'})
        if response.status_code in [200, 201]:
            print(f"✅ Posted {resource_type}: {data.get('id', 'new')}")
            return response.json()
        else:
            print(f"❌ Failed to post {resource_type}: {response.status_code}")
            print(f"Response: {response.text}")
            return None
    except Exception as e:
        print(f"❌ Error posting {resource_type}: {e}")
        return None

def main():
    print("🏥 Creating comprehensive clinical data for Sara Akka...")
    
    # Load all the JSON files
    with open('sara_conditions.json', 'r') as f:
        conditions = json.load(f)
    
    with open('sara_medications.json', 'r') as f:
        medications = json.load(f)
    
    with open('sara_observations.json', 'r') as f:
        observations = json.load(f)
    
    with open('sara_allergies.json', 'r') as f:
        allergies = json.load(f)
    
    with open('sara_immunizations.json', 'r') as f:
        immunizations = json.load(f)
    
    # Post all resources
    print("\n📋 Posting Conditions...")
    for condition in conditions:
        post_resource("Condition", condition)
        time.sleep(0.1)
    
    print("\n💊 Posting Medications...")
    for medication in medications:
        post_resource("MedicationStatement", medication)
        time.sleep(0.1)
    
    print("\n🔬 Posting Observations...")
    for observation in observations:
        post_resource("Observation", observation)
        time.sleep(0.1)
    
    print("\n⚠️ Posting Allergies...")
    for allergy in allergies:
        post_resource("AllergyIntolerance", allergy)
        time.sleep(0.1)
    
    print("\n💉 Posting Immunizations...")
    for immunization in immunizations:
        post_resource("Immunization", immunization)
        time.sleep(0.1)
    
    print("\n🎉 All clinical data posted successfully!")
    
    # Verify the data
    print("\n🔍 Verifying data in HAPI FHIR...")
    try:
        # Check patient
        patient_response = requests.get(f"{FHIR_BASE_URL}/Patient/1")
        if patient_response.status_code == 200:
            print(f"✅ Patient found: Sara Akka")
        
        # Check conditions
        conditions_response = requests.get(f"{FHIR_BASE_URL}/Condition?patient=1")
        if conditions_response.status_code == 200:
            conditions_data = conditions_response.json()
            print(f"✅ Conditions: {conditions_data.get('total', 0)} found")
        
        # Check medications
        meds_response = requests.get(f"{FHIR_BASE_URL}/MedicationStatement?patient=1")
        if meds_response.status_code == 200:
            meds_data = meds_response.json()
            print(f"✅ Medications: {meds_data.get('total', 0)} found")
        
        # Check observations
        obs_response = requests.get(f"{FHIR_BASE_URL}/Observation?patient=1")
        if obs_response.status_code == 200:
            obs_data = obs_response.json()
            print(f"✅ Observations: {obs_data.get('total', 0)} found")
        
        # Check allergies
        allergies_response = requests.get(f"{FHIR_BASE_URL}/AllergyIntolerance?patient=1")
        if allergies_response.status_code == 200:
            allergies_data = allergies_response.json()
            print(f"✅ Allergies: {allergies_data.get('total', 0)} found")
        
        # Check immunizations
        imm_response = requests.get(f"{FHIR_BASE_URL}/Immunization?patient=1")
        if imm_response.status_code == 200:
            imm_data = imm_response.json()
            print(f"✅ Immunizations: {imm_data.get('total', 0)} found")
            
    except Exception as e:
        print(f"❌ Error verifying data: {e}")

if __name__ == "__main__":
    main()



