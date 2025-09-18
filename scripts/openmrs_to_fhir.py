#!/usr/bin/env python3
import argparse
import base64
import json
import sys
import requests


def get_openmrs_session(base_url: str, user: str, password: str) -> requests.Session:
    s = requests.Session()
    # Basic auth header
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
    names = person.get("preferredName") or person.get("names", [{}])[0]
    given = [names.get("givenName")] if names.get("givenName") else []
    family = names.get("familyName")
    gender = person.get("gender")
    birthdate = person.get("birthdate")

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
    # remove None fields
    fhir = {k: v for k, v in fhir.items() if v}
    return fhir


def post_to_hapi_fhir(hapi_base: str, resource: dict):
    url = f"{hapi_base}/Patient"
    r = requests.post(url, json=resource, timeout=30)
    r.raise_for_status()
    return r.json()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--openmrs", required=True, help="OpenMRS base URL, e.g. http://localhost:8081/openmrs")
    ap.add_argument("--user", required=True)
    ap.add_argument("--password", required=True)
    ap.add_argument("--hapi", required=True, help="HAPI FHIR base, e.g. http://localhost:8080/fhir")
    ap.add_argument("--patient", default="", help="OpenMRS patient UUID (optional)")
    args = ap.parse_args()

    s = get_openmrs_session(args.openmrs, args.user, args.password)

    # If no UUID provided, fetch first patient from search (demo)
    if not args.patient:
        search = s.get(f"{args.openmrs}/ws/rest/v1/patient?q=demo", timeout=30)
        search.raise_for_status()
        results = search.json().get("results", [])
        if not results:
            print("No OpenMRS patients found via search", file=sys.stderr)
            sys.exit(1)
        args.patient = results[0]["uuid"]

    patient = fetch_openmrs_patient(s, args.openmrs, args.patient)
    fhir_patient = map_patient_to_fhir(patient)
    res = post_to_hapi_fhir(args.hapi, fhir_patient)
    print(json.dumps({"openmrs_uuid": args.patient, "posted_to_hapi": res.get("id")}, indent=2))

if __name__ == "__main__":
    main()
