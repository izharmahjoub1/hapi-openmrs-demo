#!/usr/bin/env python3
"""
Health Certificate Verification Service
For health workers to verify digital health certificates
"""

import os
import json
import jwt
from datetime import datetime
from flask import Flask, jsonify, request, render_template_string
from flask_cors import CORS
import requests
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.backends import default_backend

app = Flask(__name__)
CORS(app)

# Configuration
PKI_SERVICE_URL = os.getenv('PKI_SERVICE_URL', 'http://localhost:5001/api')
VERIFICATION_SERVICE_URL = os.getenv('VERIFICATION_SERVICE_URL', 'http://localhost:5002')

class CertificateVerifier:
    """Verifies digital health certificates using PKI"""
    
    def __init__(self, pki_service_url):
        self.pki_service_url = pki_service_url
        self.cache = {}  # Cache for public keys
    
    def get_public_key(self, issuer_id):
        """Get public key from PKI service"""
        if issuer_id in self.cache:
            return self.cache[issuer_id]
        
        try:
            response = requests.get(f"{self.pki_service_url}/pki/public-key/{issuer_id}")
            if response.status_code == 200:
                data = response.json()
                public_key_pem = data['public_key']
                
                # Parse public key
                public_key = serialization.load_pem_public_key(
                    public_key_pem.encode('utf-8'),
                    backend=default_backend()
                )
                
                self.cache[issuer_id] = public_key
                return public_key
            else:
                return None
        except Exception as e:
            print(f"Error fetching public key for {issuer_id}: {e}")
            return None
    
    def verify_certificate(self, token):
        """Verify a certificate token"""
        try:
            # Decode token header to get issuer
            header = jwt.get_unverified_header(token)
            issuer_id = header.get('iss')
            
            if not issuer_id:
                return {"valid": False, "error": "No issuer found in token"}
            
            # Get public key
            public_key = self.get_public_key(issuer_id)
            if not public_key:
                return {"valid": False, "error": f"Public key not found for issuer: {issuer_id}"}
            
            # Verify token
            payload = jwt.decode(token, public_key, algorithms=["RS256"])
            
            return {
                "valid": True,
                "payload": payload,
                "issuer": issuer_id
            }
            
        except jwt.ExpiredSignatureError:
            return {"valid": False, "error": "Certificate has expired"}
        except jwt.InvalidTokenError as e:
            return {"valid": False, "error": f"Invalid certificate: {str(e)}"}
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
    <div class="max-w-4xl mx-auto py-8 px-4">
        <!-- Header -->
        <div class="text-center mb-8">
            <h1 class="text-4xl font-bold text-gray-900 mb-4">
                Health Certificate Verification
            </h1>
            <p class="text-xl text-gray-600">
                Verify digital health certificates for pilgrims and travelers
            </p>
        </div>

        <!-- Verification Form -->
        <div class="bg-white shadow rounded-lg p-6 mb-8">
            <h2 class="text-2xl font-semibold text-gray-900 mb-4">
                Certificate Verification
            </h2>
            
            <div class="space-y-4">
                <div>
                    <label class="block text-sm font-medium text-gray-700 mb-2">
                        Certificate Token (JWT)
                    </label>
                    <textarea 
                        id="certificateToken"
                        rows="6"
                        class="w-full border border-gray-300 rounded-md px-3 py-2 focus:outline-none focus:ring-2 focus:ring-blue-500"
                        placeholder="Paste the certificate token here..."
                    ></textarea>
                </div>
                
                <div class="flex space-x-4">
                    <button 
                        onclick="verifyCertificate()"
                        class="bg-blue-600 text-white px-6 py-2 rounded-md hover:bg-blue-700 focus:outline-none focus:ring-2 focus:ring-blue-500"
                    >
                        Verify Certificate
                    </button>
                    
                    <button 
                        onclick="clearForm()"
                        class="bg-gray-600 text-white px-6 py-2 rounded-md hover:bg-gray-700 focus:outline-none focus:ring-2 focus:ring-gray-500"
                    >
                        Clear
                    </button>
                </div>
            </div>
        </div>

        <!-- Verification Result -->
        <div id="verificationResult" class="hidden">
            <!-- Result will be populated by JavaScript -->
        </div>

        <!-- Sample Certificate -->
        <div class="bg-white shadow rounded-lg p-6">
            <h3 class="text-xl font-semibold text-gray-900 mb-4">
                Sample Certificate for Testing
            </h3>
            <p class="text-gray-600 mb-4">
                Use this sample certificate token to test the verification system:
            </p>
            <div class="bg-gray-100 p-4 rounded-md">
                <code class="text-sm text-gray-800" id="sampleToken">
                    <!-- Sample token will be populated by JavaScript -->
                </code>
            </div>
            <button 
                onclick="useSampleToken()"
                class="mt-4 bg-green-600 text-white px-4 py-2 rounded-md hover:bg-green-700 focus:outline-none focus:ring-2 focus:ring-green-500"
            >
                Use Sample Token
            </button>
        </div>
    </div>

    <script>
        let sampleToken = '';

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
                    body: JSON.stringify({ token: token })
                });

                const result = await response.json();
                displayVerificationResult(result);
            } catch (error) {
                console.error('Error:', error);
                displayVerificationResult({
                    valid: false,
                    error: 'Network error: ' + error.message
                });
            }
        }

        function displayVerificationResult(result) {
            const resultDiv = document.getElementById('verificationResult');
            resultDiv.classList.remove('hidden');

            if (result.valid) {
                const payload = result.payload;
                resultDiv.innerHTML = `
                    <div class="bg-white shadow rounded-lg p-6">
                        <div class="flex items-center mb-4">
                            <div class="flex-shrink-0">
                                <div class="w-8 h-8 bg-green-500 rounded-full flex items-center justify-center">
                                    <svg class="w-5 h-5 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                                        <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M5 13l4 4L19 7"></path>
                                    </svg>
                                </div>
                            </div>
                            <div class="ml-3">
                                <h3 class="text-lg font-medium text-green-900">Certificate Valid</h3>
                                <p class="text-sm text-green-600">This certificate is authentic and valid</p>
                            </div>
                        </div>
                        
                        <div class="grid grid-cols-1 md:grid-cols-2 gap-6">
                            <div>
                                <h4 class="font-medium text-gray-900 mb-2">Patient Information</h4>
                                <div class="space-y-1 text-sm text-gray-600">
                                    <p><strong>Name:</strong> ${payload.patient?.name || 'N/A'}</p>
                                    <p><strong>ID:</strong> ${payload.patient?.id || 'N/A'}</p>
                                    <p><strong>Birth Date:</strong> ${payload.patient?.birthDate || 'N/A'}</p>
                                    <p><strong>Gender:</strong> ${payload.patient?.gender || 'N/A'}</p>
                                </div>
                            </div>
                            
                            <div>
                                <h4 class="font-medium text-gray-900 mb-2">Certificate Details</h4>
                                <div class="space-y-1 text-sm text-gray-600">
                                    <p><strong>Purpose:</strong> ${payload.purpose || 'N/A'}</p>
                                    <p><strong>Issued:</strong> ${new Date(payload.iat * 1000).toLocaleString()}</p>
                                    <p><strong>Expires:</strong> ${new Date(payload.exp * 1000).toLocaleString()}</p>
                                    <p><strong>Issuer:</strong> ${payload.iss || 'N/A'}</p>
                                </div>
                            </div>
                        </div>
                        
                        <div class="mt-6">
                            <h4 class="font-medium text-gray-900 mb-2">Health Data Included</h4>
                            <div class="grid grid-cols-1 md:grid-cols-2 gap-4">
                                <div>
                                    <h5 class="text-sm font-medium text-gray-700 mb-1">Demographics</h5>
                                    <ul class="text-sm text-gray-600">
                                        ${Object.keys(payload.health_data?.demographics || {}).map(field => 
                                            `<li>• ${field}</li>`
                                        ).join('')}
                                    </ul>
                                </div>
                                <div>
                                    <h5 class="text-sm font-medium text-gray-700 mb-1">Clinical Data</h5>
                                    <ul class="text-sm text-gray-600">
                                        ${Object.keys(payload.health_data?.clinical || {}).map(section => 
                                            `<li>• ${section}</li>`
                                        ).join('')}
                                    </ul>
                                </div>
                            </div>
                        </div>
                        
                        <div class="mt-6 p-4 bg-green-50 rounded-md">
                            <p class="text-sm text-green-800">
                                <strong>IPS Completeness Score:</strong> ${payload.metadata?.ips_completeness_score || 0}%
                            </p>
                        </div>
                    </div>
                `;
            } else {
                resultDiv.innerHTML = `
                    <div class="bg-white shadow rounded-lg p-6">
                        <div class="flex items-center mb-4">
                            <div class="flex-shrink-0">
                                <div class="w-8 h-8 bg-red-500 rounded-full flex items-center justify-center">
                                    <svg class="w-5 h-5 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                                        <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M6 18L18 6M6 6l12 12"></path>
                                    </svg>
                                </div>
                            </div>
                            <div class="ml-3">
                                <h3 class="text-lg font-medium text-red-900">Certificate Invalid</h3>
                                <p class="text-sm text-red-600">${result.error || 'Unknown error'}</p>
                            </div>
                        </div>
                    </div>
                `;
            }
        }

        function clearForm() {
            document.getElementById('certificateToken').value = '';
            document.getElementById('verificationResult').classList.add('hidden');
        }

        async function useSampleToken() {
            if (!sampleToken) {
                // Generate a sample token for testing
                try {
                    const response = await fetch('/api/sample-token');
                    const data = await response.json();
                    sampleToken = data.token;
                } catch (error) {
                    console.error('Error generating sample token:', error);
                    alert('Could not generate sample token');
                    return;
                }
            }
            
            document.getElementById('certificateToken').value = sampleToken;
            document.getElementById('sampleToken').textContent = sampleToken.substring(0, 100) + '...';
        }

        // Load sample token on page load
        window.onload = function() {
            useSampleToken();
        };
    </script>
</body>
</html>
"""

@app.route('/')
def verification_interface():
    """Main verification interface for health workers"""
    return render_template_string(VERIFICATION_TEMPLATE)

@app.route('/api/verify', methods=['POST'])
def verify_certificate():
    """Verify a certificate token"""
    try:
        data = request.get_json()
        token = data.get('token')
        
        if not token:
            return jsonify({"error": "Token is required"}), 400
        
        # Verify the certificate
        result = verifier.verify_certificate(token)
        
        return jsonify(result)
        
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/sample-token', methods=['GET'])
def generate_sample_token():
    """Generate a sample certificate token for testing"""
    try:
        # This would normally come from the main certificate service
        # For demo purposes, we'll create a mock token
        sample_payload = {
            "iss": "patient-passport-system",
            "sub": "12",
            "aud": "health-verification-system",
            "iat": int(datetime.now().timestamp()),
            "exp": int((datetime.now().timestamp() + 365 * 24 * 60 * 60)),  # 1 year
            "jti": "sample-certificate-123",
            "certificate_type": "digital_health_certificate",
            "purpose": "pilgrimage",
            "patient": {
                "id": "12",
                "name": "Mohamed Ben Salah",
                "birthDate": "1985-06-15",
                "gender": "male"
            },
            "health_data": {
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
            "metadata": {
                "ips_completeness_score": 85.0,
                "issued_at": datetime.now().isoformat(),
                "data_source": "openmrs_hapi_fhir"
            }
        }
        
        # Note: This is a mock token without proper signature
        # In production, this would be generated by the certificate service
        mock_token = jwt.encode(sample_payload, "mock-secret", algorithm="HS256")
        
        return jsonify({
            "token": mock_token,
            "note": "This is a mock token for testing purposes"
        })
        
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
