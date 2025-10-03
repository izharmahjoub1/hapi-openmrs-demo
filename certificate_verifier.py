#!/usr/bin/env python3
"""
Certificate Verification Service - Runs on port 5002
Handles certificate verification and QR code generation
"""
from flask import Flask, jsonify, request, render_template_string
from flask_cors import CORS
import qrcode
import io
import base64
import json
from datetime import datetime, timedelta
import uuid

app = Flask(__name__)

# Enable CORS for all routes
CORS(app, origins=['*'])

# Mock certificate database
certificates_db = {}

# HTML template for the certificate verification page
VERIFICATION_TEMPLATE = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Certificate Verification</title>
    <style>
        body {
            font-family: Arial, sans-serif;
            max-width: 800px;
            margin: 0 auto;
            padding: 20px;
            background-color: #f5f5f5;
        }
        .container {
            background: white;
            padding: 30px;
            border-radius: 10px;
            box-shadow: 0 2px 10px rgba(0,0,0,0.1);
        }
        .header {
            text-align: center;
            margin-bottom: 30px;
        }
        .certificate-info {
            background: #f8f9fa;
            padding: 20px;
            border-radius: 8px;
            margin: 20px 0;
        }
        .qr-code {
            text-align: center;
            margin: 20px 0;
        }
        .status {
            padding: 10px;
            border-radius: 5px;
            margin: 10px 0;
        }
        .status.valid {
            background: #d4edda;
            color: #155724;
            border: 1px solid #c3e6cb;
        }
        .status.invalid {
            background: #f8d7da;
            color: #721c24;
            border: 1px solid #f5c6cb;
        }
        .status.expired {
            background: #fff3cd;
            color: #856404;
            border: 1px solid #ffeaa7;
        }
        .form-group {
            margin: 15px 0;
        }
        .form-group label {
            display: block;
            margin-bottom: 5px;
            font-weight: bold;
        }
        .form-group input {
            width: 100%;
            padding: 10px;
            border: 1px solid #ddd;
            border-radius: 5px;
            font-size: 16px;
        }
        .btn {
            background: #007bff;
            color: white;
            padding: 12px 24px;
            border: none;
            border-radius: 5px;
            cursor: pointer;
            font-size: 16px;
            margin: 10px 5px;
        }
        .btn:hover {
            background: #0056b3;
        }
        .btn-secondary {
            background: #6c757d;
        }
        .btn-secondary:hover {
            background: #545b62;
        }
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>🏥 Health Certificate Verification</h1>
            <p>Verify the authenticity of health certificates</p>
        </div>

        <div class="form-group">
            <label for="certificateId">Certificate ID:</label>
            <input type="text" id="certificateId" placeholder="Enter certificate ID or scan QR code">
            <button class="btn" onclick="verifyCertificate()">Verify Certificate</button>
            <button class="btn btn-secondary" onclick="clearResults()">Clear</button>
        </div>

        <div id="results"></div>
    </div>

    <script>
        async function verifyCertificate() {
            const certificateId = document.getElementById('certificateId').value.trim();
            if (!certificateId) {
                alert('Please enter a certificate ID');
                return;
            }

            try {
                const response = await fetch(`/api/verify/${certificateId}`);
                const data = await response.json();
                
                displayResults(data);
            } catch (error) {
                document.getElementById('results').innerHTML = `
                    <div class="status invalid">
                        <h3>❌ Verification Failed</h3>
                        <p>Error: ${error.message}</p>
                    </div>
                `;
            }
        }

        function displayResults(data) {
            const resultsDiv = document.getElementById('results');
            
            if (data.error) {
                resultsDiv.innerHTML = `
                    <div class="status invalid">
                        <h3>❌ Certificate Not Found</h3>
                        <p>${data.error}</p>
                    </div>
                `;
                return;
            }

            const certificate = data.certificate;
            const isValid = data.isValid;
            const isExpired = new Date(certificate.expiresAt) < new Date();
            
            let statusClass = 'valid';
            let statusIcon = '✅';
            let statusText = 'Valid Certificate';
            
            if (isExpired) {
                statusClass = 'expired';
                statusIcon = '⚠️';
                statusText = 'Expired Certificate';
            } else if (!isValid) {
                statusClass = 'invalid';
                statusIcon = '❌';
                statusText = 'Invalid Certificate';
            }

            resultsDiv.innerHTML = `
                <div class="status ${statusClass}">
                    <h3>${statusIcon} ${statusText}</h3>
                </div>
                
                <div class="certificate-info">
                    <h3>📋 Certificate Details</h3>
                    <p><strong>Certificate ID:</strong> ${certificate.id}</p>
                    <p><strong>Patient ID:</strong> ${certificate.patientId}</p>
                    <p><strong>Purpose:</strong> ${certificate.purpose}</p>
                    <p><strong>Type:</strong> ${certificate.type || 'Health Certificate'}</p>
                    <p><strong>Status:</strong> ${certificate.status}</p>
                    <p><strong>Created:</strong> ${new Date(certificate.createdAt).toLocaleString()}</p>
                    <p><strong>Expires:</strong> ${new Date(certificate.expiresAt).toLocaleString()}</p>
                </div>

                <div class="qr-code">
                    <h3>📱 QR Code</h3>
                    <img src="data:image/png;base64,${data.qrCode}" alt="Certificate QR Code" style="max-width: 200px;">
                    <p><small>Scan this QR code to verify the certificate</small></p>
                </div>
            `;
        }

        function clearResults() {
            document.getElementById('results').innerHTML = '';
            document.getElementById('certificateId').value = '';
        }

        // Auto-verify on Enter key
        document.getElementById('certificateId').addEventListener('keypress', function(e) {
            if (e.key === 'Enter') {
                verifyCertificate();
            }
        });
    </script>
</body>
</html>
"""

@app.route('/')
def index():
    """Certificate verification homepage"""
    return render_template_string(VERIFICATION_TEMPLATE)

@app.route('/api/verify/<certificate_id>')
def verify_certificate(certificate_id):
    """Verify a certificate by ID"""
    try:
        # Check if certificate exists in our database
        if certificate_id not in certificates_db:
            return jsonify({
                "error": f"Certificate {certificate_id} not found",
                "certificate": None,
                "isValid": False
            }), 404

        certificate = certificates_db[certificate_id]
        
        # Check if certificate is expired
        expires_at = datetime.fromisoformat(certificate['expiresAt'].replace('Z', '+00:00'))
        is_expired = expires_at < datetime.now(expires_at.tzinfo)
        
        # Generate QR code
        qr_data = {
            "certificate_id": certificate_id,
            "patient_id": certificate['patientId'],
            "purpose": certificate['purpose'],
            "created_at": certificate['createdAt'],
            "expires_at": certificate['expiresAt'],
            "status": certificate['status']
        }
        
        qr = qrcode.QRCode(version=1, box_size=10, border=5)
        qr.add_data(json.dumps(qr_data))
        qr.make(fit=True)
        
        qr_img = qr.make_image(fill_color="black", back_color="white")
        
        # Convert QR code to base64
        img_buffer = io.BytesIO()
        qr_img.save(img_buffer, format='PNG')
        img_buffer.seek(0)
        qr_base64 = base64.b64encode(img_buffer.getvalue()).decode()
        
        return jsonify({
            "certificate": certificate,
            "isValid": not is_expired and certificate['status'] == 'approved',
            "isExpired": is_expired,
            "qrCode": qr_base64,
            "verifiedAt": datetime.now().isoformat()
        })
        
    except Exception as e:
        return jsonify({
            "error": str(e),
            "certificate": None,
            "isValid": False
        }), 500

@app.route('/api/certificates', methods=['GET'])
def list_certificates():
    """List all certificates in the database"""
    return jsonify({
        "certificates": list(certificates_db.values()),
        "total": len(certificates_db)
    })

@app.route('/api/certificates/<certificate_id>', methods=['GET'])
def get_certificate(certificate_id):
    """Get a specific certificate"""
    if certificate_id not in certificates_db:
        return jsonify({"error": "Certificate not found"}), 404
    
    return jsonify(certificates_db[certificate_id])

@app.route('/api/certificates', methods=['POST'])
def create_certificate():
    """Create a new certificate (for testing)"""
    try:
        data = request.get_json()
        
        certificate = {
            "id": data.get('id', f"cert-{uuid.uuid4().hex[:8]}"),
            "patientId": data.get('patientId'),
            "purpose": data.get('purpose', 'general'),
            "type": data.get('type', 'health_certificate'),
            "status": "approved",
            "createdAt": datetime.now().isoformat(),
            "expiresAt": (datetime.now() + timedelta(days=365)).isoformat(),
            "data": data.get('data', {})
        }
        
        certificates_db[certificate['id']] = certificate
        
        return jsonify(certificate), 201
        
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/health')
def health():
    """Health check"""
    return jsonify({
        "status": "healthy",
        "service": "Certificate Verification",
        "timestamp": datetime.now().isoformat(),
        "total_certificates": len(certificates_db)
    })

if __name__ == '__main__':
    print("Certificate Verification Service Starting...")
    print("Access at: http://localhost:5002")
    print("Certificate verification and QR code generation available")
    app.run(host='0.0.0.0', port=5002, debug=True)
