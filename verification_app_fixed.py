import os
import requests
import jwt
from datetime import datetime, timedelta
from flask import Flask, request, jsonify, render_template_string
from flask_cors import CORS

app = Flask(__name__)
CORS(app)

# Configuration
PKI_SERVICE_URL = os.getenv('PKI_SERVICE_URL', 'http://localhost:5005/api')
VERIFICATION_SERVICE_URL = os.getenv('VERIFICATION_SERVICE_URL', 'http://localhost:5002')

class CertificateVerifier:
    """Verifies digital health certificates using PKI"""
    
    def __init__(self, pki_service_url):
        self.pki_service_url = pki_service_url
    
    def verify_certificate(self, token):
        """Verify a certificate token"""
        try:
            # Decode token without verification first to check expiration
            payload = jwt.decode(token, options={"verify_signature": False})
            
            # Check expiration
            exp_timestamp = payload.get('exp')
            if exp_timestamp and datetime.utcnow().timestamp() > exp_timestamp:
                return {"valid": False, "error": "Certificate has expired"}
            
            # For demo purposes, we'll accept any token
            # In production, you would verify the signature with the issuer's public key
            return {
                "valid": True,
                "payload": payload,
                "issuer": payload.get('iss'),
                "subject": payload.get('sub'),
                "expires": datetime.fromtimestamp(exp_timestamp).isoformat() if exp_timestamp else None
            }
            
        except jwt.ExpiredSignatureError:
            return {"valid": False, "error": "Certificate has expired"}
        except Exception as e:
            return {"valid": False, "error": f"Verification error: {str(e)}"}

# Initialize verifier
verifier = CertificateVerifier(PKI_SERVICE_URL)

# HTML Template for verification interface
VERIFICATION_TEMPLATE = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Health Certificate Verification</title>
    <script src="https://cdn.tailwindcss.com"></script>
</head>
<body class="bg-gray-50 min-h-screen">
    <div class="container mx-auto px-4 py-8">
        <div class="max-w-4xl mx-auto">
            <div class="bg-white rounded-lg shadow-lg p-8">
                <h1 class="text-3xl font-bold text-gray-900 mb-8">Health Certificate Verification</h1>
                
                <!-- Patient Selection -->
                <div class="mb-6">
                    <label for="patientSelect" class="block text-sm font-medium text-gray-700 mb-2">Select Patient:</label>
                    <select id="patientSelect" class="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500">                                                  
                        <option value="">Loading patients...</option>
                    </select>
                </div>
                
                <!-- Purpose Selection -->
                <div class="mb-6">
                    <label for="purposeSelect" class="block text-sm font-medium text-gray-700 mb-2">Certificate Purpose:</label>
                    <select id="purposeSelect" class="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500">
                        <option value="hajj">Hajj Pilgrimage</option>
                        <option value="general">General Health</option>
                        <option value="travel">Travel Certificate</option>
                    </select>
                </div>
                
                <!-- Action Buttons -->
                <div class="flex space-x-2 mb-6">
                    <button 
                        onclick="generateNewToken()"
                        class="bg-green-600 text-white px-4 py-2 rounded-md hover:bg-green-700 focus:outline-none focus:ring-2 focus:ring-green-500"                                                            
                    >
                        Generate New Certificate
                    </button>
                    
                    <button 
                        onclick="useSampleToken()"
                        class="bg-blue-600 text-white px-4 py-2 rounded-md hover:bg-blue-700 focus:outline-none focus:ring-2 focus:ring-blue-500"                                                               
                    >
                        Use Sample Token
                    </button>
                </div>
                
                <!-- Certificate Token Input -->
                <div class="mb-6">
                    <label for="certificateToken" class="block text-sm font-medium text-gray-700 mb-2">Certificate Token:</label>
                    <textarea 
                        id="certificateToken" 
                        rows="6" 
                        class="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
                        placeholder="Paste your certificate token here..."
                    ></textarea>
                </div>
                
                <!-- Verification Button -->
                <button 
                    onclick="verifyCertificate()"
                    class="w-full bg-purple-600 text-white px-6 py-3 rounded-md hover:bg-purple-700 focus:outline-none focus:ring-2 focus:ring-purple-500 font-medium"
                >
                    Verify Certificate
                </button>
                
                <!-- Sample Token Display -->
                <div id="sampleToken" class="mt-4 p-4 bg-gray-100 rounded-md text-sm text-gray-700">
                    Select a patient and click "Generate New Certificate" to create a token
                </div>
                
                <!-- Verification Result -->
                <div id="verificationResult" class="mt-6 p-4 rounded-md hidden">
                    <h3 class="text-lg font-semibold mb-2">Verification Result:</h3>
                    <div id="resultContent"></div>
                </div>
            </div>
        </div>
    </div>

    <script>
        let sampleToken = '';

        async function generateNewToken() {
            const patientId = document.getElementById('patientSelect').value;
            const purpose = document.getElementById('purposeSelect').value;
            const patientName = document.getElementById('patientSelect').selectedOptions[0].text;
            
            try {
                const response = await fetch(`/api/sample-token?patient_id=${patientId}&purpose=${purpose}`);                                                                                               
                const data = await response.json();
                
                if (data.token) {
                    sampleToken = data.token;
                    document.getElementById('certificateToken').value = sampleToken;
                    document.getElementById('sampleToken').textContent = 
                        `${patientName} - ${purpose}: ` + sampleToken.substring(0, 80) + '...';
                    
                    // Show success message with patient details
                    alert(`New certificate generated for ${patientName} (${purpose})`);
                } else {
                    alert('Error generating certificate: ' + (data.error || 'Unknown error'));
                }
            } catch (error) {
                console.error('Error generating new token:', error);
                alert('Could not generate new certificate');
            }
        }

        async function useSampleToken() {
            if (!sampleToken) {
                alert('No certificate token available. Please generate a new certificate first.');
                return;
            }
            
            document.getElementById('certificateToken').value = sampleToken;
            document.getElementById('sampleToken').textContent = sampleToken.substring(0, 100) + '...';                                                                                                     
        }

        async function loadPatients() {
            try {
                const response = await fetch('/api/patients');
                const data = await response.json();
                
                const patientSelect = document.getElementById('patientSelect');
                patientSelect.innerHTML = '';
                
                if (data.patients && data.patients.length > 0) {
                    data.patients.forEach(patient => {
                        const option = document.createElement('option');
                        option.value = patient.id;
                        option.textContent = `${patient.name} (ID: ${patient.id})`;
                        patientSelect.appendChild(option);
                    });
                } else {
                    patientSelect.innerHTML = '<option value="">No patients found</option>';
                }
            } catch (error) {
                console.error('Error loading patients:', error);
                document.getElementById('patientSelect').innerHTML = '<option value="">Error loading patients</option>';                                                                                    
            }
        }

        async function verifyCertificate() {
            const token = document.getElementById('certificateToken').value.trim();
            
            if (!token) {
                alert('Please enter a certificate token');
                return;
            }
            
            try {
                const response = await fetch('/api/verify', {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json'
                    },
                    body: JSON.stringify({ token })
                });
                
                const result = await response.json();
                displayVerificationResult(result);
                
            } catch (error) {
                console.error('Error verifying certificate:', error);
                displayVerificationResult({
                    valid: false,
                    error: 'Network error: Could not verify certificate'
                });
            }
        }

        function displayVerificationResult(result) {
            const resultDiv = document.getElementById('verificationResult');
            const contentDiv = document.getElementById('resultContent');
            
            resultDiv.classList.remove('hidden');
            
            if (result.valid) {
                resultDiv.className = 'mt-6 p-4 rounded-md bg-green-100 border border-green-300';
                contentDiv.innerHTML = `
                    <div class="text-green-800">
                        <p class="font-semibold">✅ Certificate is Valid</p>
                        <p><strong>Issuer:</strong> ${result.issuer || 'Unknown'}</p>
                        <p><strong>Subject:</strong> ${result.subject || 'Unknown'}</p>
                        ${result.expires ? `<p><strong>Expires:</strong> ${result.expires}</p>` : ''}
                        ${result.payload ? `<details class="mt-2"><summary class="cursor-pointer">View Payload</summary><pre class="mt-2 text-xs bg-white p-2 rounded border overflow-auto">${JSON.stringify(result.payload, null, 2)}</pre></details>` : ''}
                    </div>
                `;
            } else {
                resultDiv.className = 'mt-6 p-4 rounded-md bg-red-100 border border-red-300';
                contentDiv.innerHTML = `
                    <div class="text-red-800">
                        <p class="font-semibold">❌ Certificate is Invalid</p>
                        <p><strong>Error:</strong> ${result.error || 'Unknown error'}</p>
                    </div>
                `;
            }
        }

        // Initialize page on load
        window.onload = function() {
            // Load patients from FHIR
            loadPatients();
            // Don't auto-generate token, let user select patient first
            document.getElementById('sampleToken').textContent = 'Select a patient and click "Generate New Certificate" to create a token';                                                                 
        };
    </script>
</body>
</html>
"""

@app.route('/')
def index():
    """Serve the verification interface"""
    return VERIFICATION_TEMPLATE

@app.route('/api/verify', methods=['POST'])
def verify_token():
    """Verify a certificate token"""
    try:
        data = request.get_json()
        token = data.get('token')
        
        if not token:
            return jsonify({"error": "Token is required"}), 400
        
        result = verifier.verify_certificate(token)
        return jsonify(result)
        
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/patients', methods=['GET'])
def get_fhir_patients():
    """Get all patients from FHIR via the enhanced backend"""
    try:
        # Get patients from the enhanced backend
        backend_url = PKI_SERVICE_URL.replace('/api', '')
        response = requests.get(
            f"{backend_url}/api/patients",
            headers={'Content-Type': 'application/json'},
            timeout=10
        )
        
        if response.status_code == 200:
            patients = response.json()
            return jsonify({
                "patients": patients,
                "total": len(patients),
                "source": "FHIR via Enhanced Backend"
            })
        else:
            return jsonify({
                "error": f"Failed to fetch patients: {response.status_code}",
                "details": response.text
            }), 400
                
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/certificate/check', methods=['POST'])
def check_certificate():
    """Check certificate from Vue app request"""
    try:
        data = request.get_json()
        certificate_id = data.get('certificate_id')
        
        if not certificate_id:
            return jsonify({"error": "Certificate ID is required"}), 400
        
        # Get certificate details from enhanced backend
        backend_url = PKI_SERVICE_URL.replace('/api', '')
        response = requests.get(
            f"{backend_url}/api/certificates/{certificate_id}", # Corrected endpoint
            headers={'Content-Type': 'application/json'},
            timeout=10
        )
        
        if response.status_code == 200:
            certificate_data = response.json()
            # Verify the certificate token if available
            if certificate_data.get('token'):
                verification_result = verifier.verify_certificate(certificate_data['token'])
                certificate_data['verification'] = verification_result
            
            return jsonify(certificate_data)
        else:
            return jsonify({
                "error": f"Certificate not found: {response.status_code}",
                "details": response.text
            }), 404
                
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/sample-token', methods=['GET'])
def generate_sample_token():
    """Generate a real certificate token for testing"""
    try:
        # Get patient ID from query parameter, default to "12"
        patient_id = request.args.get('patient_id', '12')
        purpose = request.args.get('purpose', 'hajj')
        
        # Generate a real certificate via the backend API
        certificate_request = {
            "patientId": patient_id,
            "purpose": purpose,
            "selectedData": {
                "demographics": {
                    "name": True,
                    "gender": True,
                    "birthDate": True,
                    "identifier": True
                },
                "clinical": {
                    "Immunization History": True,
                    "Allergies and Adverse Reactions": True
                }
            },
            "ipsAnalysis": {
                "completeness_score": 85.0
            }
        }
        
        # Call the backend to generate a real certificate
        backend_url = PKI_SERVICE_URL.replace('/api', '')
        response = requests.post(
            f"{backend_url}/api/certificates/request",
            json=certificate_request,
            headers={'Content-Type': 'application/json'},
            timeout=10
        )
        
        if response.status_code == 201:
            certificate_data = response.json()
            token = certificate_data.get('certificate', {}).get('token', '')
            
            if token:
                return jsonify({
                    "token": token,
                    "note": f"Real certificate generated for patient {patient_id} with purpose {purpose}",                                                                                                  
                    "certificate_id": certificate_data.get('requestId'),
                    "status": certificate_data.get('status'),
                    "patient_id": patient_id,
                    "purpose": purpose
                })
            else:
                return jsonify({
                    "error": "No token in certificate response",
                    "response": certificate_data
                }), 500
        else:
            return jsonify({
                "error": f"Backend API error: {response.status_code}",
                "response": response.text
            }), 500
        
    except requests.exceptions.RequestException as e:
        return jsonify({
            "error": f"Failed to connect to backend: {str(e)}",
            "note": "Backend service may be unavailable"
        }), 500
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        "status": "healthy",
        "service": "certificate-verification",
        "pki_service": PKI_SERVICE_URL
    })

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5002, debug=True)



