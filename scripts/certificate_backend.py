#!/usr/bin/env python3
"""
Certificate Backend - Generates JWT tokens and QR codes compatible with the verification service
"""
from flask import Flask, jsonify, request
from flask_cors import CORS
import jwt
import qrcode
import io
import base64
import json
import requests
from datetime import datetime, timedelta
import uuid
import os

app = Flask(__name__)

# Enable CORS for all routes
CORS(app, origins=['*'])

# JWT secret key (in production, this should be a secure secret)
JWT_SECRET = "health-certificate-secret-key-2024"

# FHIR server configuration
if os.path.exists('/.dockerenv'):
    FHIR_BASE_URL = "http://host.docker.internal:8082/fhir"
else:
    FHIR_BASE_URL = "http://localhost:8082/fhir"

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

def generate_jwt_token(patient_id, patient_data, purpose, health_data):
    """Generate a JWT token for the certificate"""
    now = datetime.utcnow()
    
    payload = {
        "iss": "Health Certificate Authority",
        "sub": patient_id,
        "aud": "certificate-verification-service",
        "iat": int(now.timestamp()),
        "exp": int((now + timedelta(days=365)).timestamp()),
        "patient": {
            "id": patient_id,
            "name": patient_data.get("name", "Unknown"),
            "birthDate": patient_data.get("birthDate", ""),
            "gender": patient_data.get("gender", "")
        },
        "purpose": purpose,
        "health_data": health_data,
        "metadata": {
            "ips_completeness_score": 85,
            "generated_by": "Enhanced Vue Backend"
        }
    }
    
    token = jwt.encode(payload, JWT_SECRET, algorithm="HS256")
    return token

def generate_qr_code(token):
    """Generate QR code for the JWT token"""
    qr = qrcode.QRCode(version=1, box_size=10, border=5)
    qr.add_data(token)
    qr.make(fit=True)
    
    qr_img = qr.make_image(fill_color="black", back_color="white")
    
    # Convert QR code to base64
    img_buffer = io.BytesIO()
    qr_img.save(img_buffer, format='PNG')
    img_buffer.seek(0)
    qr_base64 = base64.b64encode(img_buffer.getvalue()).decode()
    
    return qr_base64

@app.route('/api/certificates/request', methods=['POST'])
def request_certificate():
    """Request a new certificate and generate JWT token"""
    try:
        request_data = request.get_json()
        patient_id = request_data.get("patientId")
        purpose = request_data.get("purpose", "general")
        
        # Get patient data from FHIR
        patient_response = requests.get(f"{FHIR_BASE_URL}/Patient/{patient_id}")
        if patient_response.status_code != 200:
            return jsonify({"error": "Patient not found"}), 404
        
        patient = patient_response.json()
        patient_data = {
            "name": _extract_name(patient),
            "birthDate": patient.get("birthDate", ""),
            "gender": patient.get("gender", "")
        }
        
        # Prepare health data
        health_data = {
            "demographics": request_data.get("selectedData", {}).get("demographics", {}),
            "clinical": request_data.get("selectedData", {}).get("clinical", {})
        }
        
        # Generate JWT token
        token = generate_jwt_token(patient_id, patient_data, purpose, health_data)
        
        # Generate QR code
        qr_code = generate_qr_code(token)
        
        # Create certificate response
        certificate = {
            "id": f"cert-{uuid.uuid4().hex[:8]}",
            "patientId": patient_id,
            "purpose": purpose,
            "status": "approved",
            "createdAt": datetime.now().isoformat(),
            "expiresAt": (datetime.now() + timedelta(days=365)).isoformat(),
            "token": token,
            "qrCode": qr_code,
            "verificationUrl": f"http://localhost:5002?token={token}",
            "data": health_data
        }
        
        return jsonify(certificate)
        
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/certificates/hajj', methods=['POST'])
def prepare_hajj_certificate():
    """Prepare enhanced Hajj certificate with JWT token"""
    try:
        request_data = request.get_json()
        patient_id = request_data.get("patientId")
        purpose = request_data.get("purpose", "hajj")
        
        # Get patient data from FHIR
        patient_response = requests.get(f"{FHIR_BASE_URL}/Patient/{patient_id}")
        if patient_response.status_code != 200:
            return jsonify({"error": "Patient not found"}), 404
        
        patient = patient_response.json()
        patient_data = {
            "name": _extract_name(patient),
            "birthDate": patient.get("birthDate", ""),
            "gender": patient.get("gender", "")
        }
        
        # Enhanced health data for Hajj
        health_data = {
            "demographics": {
                "name": True,
                "birthDate": True,
                "gender": True,
                "address": True,
                "phone": True
            },
            "clinical": {
                "conditions": True,
                "medications": True,
                "immunizations": True,
                "vital_signs": False
            }
        }
        
        # Generate JWT token
        token = generate_jwt_token(patient_id, patient_data, purpose, health_data)
        
        # Generate QR code
        qr_code = generate_qr_code(token)
        
        # Create enhanced Hajj certificate
        certificate = {
            "id": f"hajj-cert-{uuid.uuid4().hex[:8]}",
            "patientId": patient_id,
            "purpose": purpose,
            "status": "approved",
            "createdAt": datetime.now().isoformat(),
            "expiresAt": (datetime.now() + timedelta(days=180)).isoformat(),
            "type": "hajj_health_certificate",
            "token": token,
            "qrCode": qr_code,
            "verificationUrl": f"http://localhost:5002?token={token}",
            "data": health_data
        }
        
        enhanced_data = {
            "patient_data": patient_data
        }
        
        return jsonify({
            "certificate": certificate,
            "enhanced_data": enhanced_data
        })
        
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/')
def index():
    """Certificate management HTML interface"""
    return '''
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Certificate Management</title>
    <script src="https://cdn.tailwindcss.com"></script>
</head>
<body class="bg-gray-50 min-h-screen">
    <div class="max-w-4xl mx-auto py-8 px-4">
        <div class="text-center mb-8">
            <h1 class="text-4xl font-bold text-gray-900 mb-4">Certificate Management</h1>
            <p class="text-xl text-gray-600">Generate and manage health certificates</p>
        </div>
        
        <div class="bg-white shadow rounded-lg p-6">
            <h2 class="text-2xl font-semibold text-gray-900 mb-4">Generate Certificate</h2>
            
            <div class="mb-4">
                <label class="block text-sm font-medium text-gray-700 mb-2">Patient ID:</label>
                <input type="text" id="patientId" value="6" class="w-full px-3 py-2 border border-gray-300 rounded-md">
            </div>
            
            <div class="mb-4">
                <label class="block text-sm font-medium text-gray-700 mb-2">Purpose:</label>
                <select id="purpose" class="w-full px-3 py-2 border border-gray-300 rounded-md">
                    <option value="hajj">Hajj</option>
                    <option value="pilgrimage">Pilgrimage</option>
                    <option value="travel">Travel</option>
                </select>
            </div>
            
            <button onclick="generateCertificate()" class="bg-blue-600 text-white px-6 py-2 rounded-md hover:bg-blue-700">
                Generate Certificate
            </button>
            
            <div id="result" class="mt-6 hidden"></div>
        </div>
    </div>
    
    <script>
        async function generateCertificate() {
            const patientId = document.getElementById('patientId').value;
            const purpose = document.getElementById('purpose').value;
            
            try {
                const response = await fetch('/api/certificates/request', {
                    method: 'POST',
                    headers: {'Content-Type': 'application/json'},
                    body: JSON.stringify({
                        patientId: patientId,
                        purpose: purpose,
                        selectedData: {
                            demographics: {name: true, birthDate: true, gender: true},
                            clinical: {conditions: true, medications: true}
                        }
                    })
                });
                
                const data = await response.json();
                displayResult(data);
            } catch (error) {
                document.getElementById('result').innerHTML = '<div class="text-red-600">Error: ' + error.message + '</div>';
                document.getElementById('result').classList.remove('hidden');
            }
        }
        
        function displayResult(certificate) {
            const resultDiv = document.getElementById('result');
            resultDiv.innerHTML = `
                <div class="bg-green-50 p-4 rounded-md">
                    <h3 class="text-lg font-semibold text-green-900 mb-2">Certificate Generated Successfully!</h3>
                    <p><strong>Certificate ID:</strong> ${certificate.id}</p>
                    <p><strong>Patient ID:</strong> ${certificate.patientId}</p>
                    <p><strong>Purpose:</strong> ${certificate.purpose}</p>
                    <p><strong>Status:</strong> ${certificate.status}</p>
                    
                    <div class="mt-4">
                        <h4 class="font-medium mb-2">QR Code:</h4>
                        <img src="data:image/png;base64,${certificate.qrCode}" alt="QR Code" class="border">
                    </div>
                    
                    <div class="mt-4">
                        <h4 class="font-medium mb-2">Verification URL:</h4>
                        <a href="${certificate.verificationUrl}" target="_blank" class="text-blue-600 hover:underline">
                            ${certificate.verificationUrl}
                        </a>
                    </div>
                </div>
            `;
            resultDiv.classList.remove('hidden');
        }
    </script>
</body>
</html>
    '''

@app.route('/api/sample-token')
def generate_sample_token():
    """Generate a sample JWT token for testing (compatible with verification service)"""
    try:
        patient_id = request.args.get('patient_id', '6')
        purpose = request.args.get('purpose', 'hajj')
        
        # Mock patient data
        patient_data = {
            "name": "Sara Akka",
            "birthDate": "1990-05-15",
            "gender": "female"
        }
        
        # Mock health data
        health_data = {
            "demographics": {
                "name": True,
                "birthDate": True,
                "gender": True
            },
            "clinical": {
                "conditions": True,
                "medications": True
            }
        }
        
        # Generate JWT token
        token = generate_jwt_token(patient_id, patient_data, purpose, health_data)
        
        return jsonify({
            "token": token,
            "patient_id": patient_id,
            "purpose": purpose
        })
        
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/health')
def health():
    """Health check"""
    return jsonify({
        "status": "healthy",
        "service": "Certificate Backend",
        "timestamp": datetime.now().isoformat()
    })

if __name__ == '__main__':
    print("Certificate Backend Starting...")
    print("JWT token generation and QR code creation available")
    print("Access at: http://localhost:5001")
    app.run(host='0.0.0.0', port=5001, debug=True)
