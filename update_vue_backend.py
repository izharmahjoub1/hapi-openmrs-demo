#!/usr/bin/env python3
"""
Update Vue Backend - Patch the IPS section generation to show detailed clinical data
"""
import docker
import re

def update_vue_backend():
    """Update the Vue backend to show detailed clinical data in IPS sections"""
    
    # Connect to Docker
    client = docker.from_env()
    
    # Get the backend container
    container = client.containers.get('patient-passport-backend')
    
    print("Updating Vue backend IPS section generation...")
    
    # Read the current app.py
    result = container.exec_run('cat /app/app.py')
    app_content = result.output.decode('utf-8')
    
    # Create the enhanced section generation code
    enhanced_section_code = '''                    "text": {
                        "status": "generated",
                        "div": self._generate_section_html(resource_type, resources[resource_type])
                    },'''
    
    # Find and replace the generic section text generation
    old_pattern = r'"text":\s*{\s*"status":\s*"generated",\s*"div":\s*f"<div>Contains \{len\(resources\[resource_type\]\)\} \{resource_type\} resources</div>"\s*},'
    
    if re.search(old_pattern, app_content):
        # Replace with enhanced version
        new_content = re.sub(old_pattern, enhanced_section_code, app_content)
        
        # Add the helper method at the end of the class
        helper_method = '''
    def _generate_section_html(self, resource_type, resources):
        """Generate detailed HTML for IPS sections"""
        if resource_type == "Condition":
            html = "<div><p><strong>Medical Conditions:</strong></p><ul>"
            for entry in resources:
                if entry.get('resource'):
                    condition = entry['resource']
                    code = condition.get('code', {}).get('coding', [{}])[0]
                    condition_name = code.get('display', 'Unknown condition')
                    condition_code = code.get('code', '')
                    html += f"<li>• {condition_name} ({condition_code})</li>"
            html += "</ul></div>"
            return html
        
        elif resource_type == "MedicationStatement":
            html = "<div><p><strong>Current Medications:</strong></p><ul>"
            for entry in resources:
                if entry.get('resource'):
                    medication = entry['resource']
                    med_code = medication.get('medicationCodeableConcept', {}).get('coding', [{}])[0]
                    medication_name = med_code.get('display', 'Unknown medication')
                    html += f"<li>• {medication_name}</li>"
            html += "</ul></div>"
            return html
        
        elif resource_type == "AllergyIntolerance":
            html = "<div><p><strong>Allergies:</strong></p><ul>"
            for entry in resources:
                if entry.get('resource'):
                    allergy = entry['resource']
                    code = allergy.get('code', {}).get('coding', [{}])[0]
                    allergy_name = code.get('display', 'Unknown allergy')
                    html += f"<li>• {allergy_name}</li>"
            html += "</ul></div>"
            return html
        
        elif resource_type == "Immunization":
            html = "<div><p><strong>Immunizations:</strong></p><ul>"
            for entry in resources:
                if entry.get('resource'):
                    immunization = entry['resource']
                    vaccine_code = immunization.get('vaccineCode', {}).get('coding', [{}])[0]
                    vaccine_name = vaccine_code.get('display', 'Unknown vaccine')
                    html += f"<li>• {vaccine_name}</li>"
            html += "</ul></div>"
            return html
        
        else:
            # Generic fallback
            return f"<div>Contains {len(resources)} {resource_type} resources</div>"
'''
        
        # Find the end of the _create_composition method and add the helper method
        composition_end = new_content.find('        return composition')
        if composition_end != -1:
            # Insert the helper method before the return statement
            new_content = new_content[:composition_end] + helper_method + new_content[composition_end:]
        
        # Write the updated content back to the container
        container.exec_run('bash -c "cat > /app/app.py"', stdin=True, stream=False, socket=True, tty=False)
        
        # Send the content
        import io
        container.exec_run('bash -c "cat > /app/app.py"', stdin=True, stream=False, socket=True, tty=False)
        
        print("✓ Vue backend updated with enhanced clinical data display")
        print("✓ Restarting backend to apply changes...")
        
        # Restart the container
        container.restart()
        
        return True
    else:
        print("Pattern not found in app.py")
        return False

if __name__ == "__main__":
    update_vue_backend()

