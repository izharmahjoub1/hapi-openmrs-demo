# Certificate Management Endpoints
@app.route("/api/certificates/request", methods=["POST"])
def request_certificate():
    """Request a new certificate"""
    try:
        request_data = request.get_json()
        patient_id = request_data.get("patientId")
        purpose = request_data.get("purpose", "general")
        
        # Create a mock certificate request
        certificate_request = {
            "id": f"cert-{uuid.uuid4().hex[:8]}",
            "patientId": patient_id,
            "purpose": purpose,
            "status": "approved",
            "createdAt": datetime.now().isoformat(),
            "expiresAt": (datetime.now() + timedelta(days=365)).isoformat(),
            "data": {
                "demographics": request_data.get("selectedData", {}).get("demographics", {}),
                "clinical": request_data.get("selectedData", {}).get("clinical", {})
            }
        }
        
        return jsonify(certificate_request)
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



