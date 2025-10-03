#!/usr/bin/env python3
import json
import requests
import sys

def post_claim_to_hapi(hapi_base_url, claim_data):
    """Post a FHIR Claim resource to HAPI FHIR server"""
    url = f"{hapi_base_url}/Claim"
    
    try:
        response = requests.post(url, json=claim_data, timeout=30)
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        print(f"Error posting claim {claim_data.get('id', 'unknown')}: {e}", file=sys.stderr)
        if hasattr(e, 'response') and e.response is not None:
            print(f"Response: {e.response.text}", file=sys.stderr)
        return None

def main():
    hapi_base = "http://localhost:8082/fhir"
    
    # Load the prescription claims
    try:
        with open('sara_prescription_claims.json', 'r') as f:
            claims = json.load(f)
    except FileNotFoundError:
        print("Error: sara_prescription_claims.json not found", file=sys.stderr)
        sys.exit(1)
    except json.JSONDecodeError as e:
        print(f"Error parsing JSON: {e}", file=sys.stderr)
        sys.exit(1)
    
    print(f"Posting {len(claims)} prescription claims for Sara Akka to HAPI FHIR...")
    
    posted_claims = []
    for i, claim in enumerate(claims, 1):
        print(f"Posting claim {i}/{len(claims)}: {claim['id']}")
        result = post_claim_to_hapi(hapi_base, claim)
        
        if result:
            posted_claims.append({
                "original_id": claim["id"],
                "hapi_id": result.get("id"),
                "status": "success"
            })
            print(f"  ✓ Posted successfully with HAPI ID: {result.get('id')}")
        else:
            posted_claims.append({
                "original_id": claim["id"],
                "status": "failed"
            })
            print(f"  ✗ Failed to post")
    
    print(f"\nSummary:")
    print(f"Successfully posted: {len([c for c in posted_claims if c['status'] == 'success'])}")
    print(f"Failed: {len([c for c in posted_claims if c['status'] == 'failed'])}")
    
    # Save results
    with open('sara_claims_posted.json', 'w') as f:
        json.dump({"posted_claims": posted_claims}, f, indent=2)
    
    print(f"\nResults saved to: sara_claims_posted.json")

if __name__ == "__main__":
    main()

