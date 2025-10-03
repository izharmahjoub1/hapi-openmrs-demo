#!/usr/bin/env python3
"""
Final Vue Backend Fix - Directly update the IPS section text generation
"""
import docker
import re

def fix_vue_backend():
    """Fix the Vue backend to show actual clinical data"""
    
    # Connect to Docker
    client = docker.from_env()
    container = client.containers.get('patient-passport-backend')
    
    print("Fixing Vue backend IPS display...")
    
    # Read current app.py
    result = container.exec_run('cat /app/app.py')
    app_content = result.output.decode('utf-8')
    
    # Create a simple replacement for the section text generation
    # Find the specific line that generates the generic text
    old_line = '                        "div": f"<div>Contains {len(resources[resource_type])} {resource_type} resources</div>"'
    
    if old_line in app_content:
        # Replace with enhanced text generation
        new_line = '''                        "div": self._get_enhanced_section_text(resource_type, resources[resource_type])'''
        
        app_content = app_content.replace(old_line, new_line)
        
        # Add the helper method before the return statement
        helper_method = '''
    def _get_enhanced_section_text(self, resource_type, resources):
        """Generate enhanced section text with actual data"""
        if resource_type == "Condition":
            condition_list = []
            for entry in resources:
                if entry.get('resource'):
                    condition = entry['resource']
                    code = condition.get('code', {}).get('coding', [{}])[0]
                    condition_name = code.get('display', 'Unknown condition')
                    condition_code = code.get('code', '')
                    condition_list.append(f"• {condition_name} ({condition_code})")
            
            if condition_list:
                return f"<div><p><strong>Medical Conditions:</strong></p><ul>{''.join([f'<li>{cond}</li>' for cond in condition_list])}</ul></div>"
            else:
                return "<div><p><strong>Medical Conditions:</strong></p><p>No conditions recorded</p></div>"
        
        elif resource_type == "MedicationStatement":
            med_list = []
            for entry in resources:
                if entry.get('resource'):
                    medication = entry['resource']
                    med_code = medication.get('medicationCodeableConcept', {}).get('coding', [{}])[0]
                    medication_name = med_code.get('display', 'Unknown medication')
                    med_list.append(f"• {medication_name}")
            
            if med_list:
                return f"<div><p><strong>Current Medications:</strong></p><ul>{''.join([f'<li>{med}</li>' for med in med_list])}</ul></div>"
            else:
                return "<div><p><strong>Current Medications:</strong></p><p>No medications recorded</p></div>"
        
        elif resource_type == "AllergyIntolerance":
            allergy_list = []
            for entry in resources:
                if entry.get('resource'):
                    allergy = entry['resource']
                    code = allergy.get('code', {}).get('coding', [{}])[0]
                    allergy_name = code.get('display', 'Unknown allergy')
                    allergy_list.append(f"• {allergy_name}")
            
            if allergy_list:
                return f"<div><p><strong>Allergies:</strong></p><ul>{''.join([f'<li>{allergy}</li>' for allergy in allergy_list])}</ul></div>"
            else:
                return "<div><p><strong>Allergies:</strong></p><p>No known allergies</p></div>"
        
        else:
            return f"<div>Contains {len(resources)} {resource_type} resources</div>"

'''
        
        # Insert the helper method before the return statement
        return_pos = app_content.find('        return composition')
        if return_pos != -1:
            app_content = app_content[:return_pos] + helper_method + app_content[return_pos:]
        
        # Write the updated content back to the container
        container.exec_run('bash -c "echo \'%s\' > /app/app.py" % (app_content.replace("'", "'\\''"))', shell=True)
        
        print("✓ Vue backend updated with enhanced clinical data display")
        
        # Restart the container
        print("✓ Restarting Vue backend...")
        container.restart()
        
        return True
    else:
        print("❌ Could not find the section text generation line")
        return False

if __name__ == "__main__":
    fix_vue_backend()

