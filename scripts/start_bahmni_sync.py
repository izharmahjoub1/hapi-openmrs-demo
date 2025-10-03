#!/usr/bin/env python3
"""
Script de démarrage pour la synchronisation Bahmni vers HAPI FHIR
Ce script facilite la synchronisation des données entre Bahmni et HAPI FHIR
"""

import subprocess
import sys
import time
import requests
import json


def check_service_health(url: str, service_name: str) -> bool:
    """Vérifier si un service est accessible"""
    try:
        response = requests.get(url, timeout=10)
        return response.status_code in [200, 404]  # 404 is OK for some FHIR endpoints
    except requests.exceptions.RequestException:
        print(f"❌ {service_name} n'est pas accessible à {url}")
        return False


def wait_for_services():
    """Attendre que tous les services soient prêts"""
    services = [
        ("http://localhost:8082/fhir/metadata", "HAPI FHIR"),
        ("http://localhost:8084/openmrs", "Bahmni"),
    ]
    
    print("🔄 Vérification des services...")
    max_attempts = 30
    attempt = 0
    
    while attempt < max_attempts:
        all_ready = True
        for url, name in services:
            if not check_service_health(url, name):
                all_ready = False
                break
        
        if all_ready:
            print("✅ Tous les services sont prêts!")
            return True
        
        attempt += 1
        print(f"⏳ Tentative {attempt}/{max_attempts} - Attente des services...")
        time.sleep(10)
    
    print("❌ Timeout: Les services ne sont pas prêts après 5 minutes")
    return False


def run_bahmni_sync():
    """Exécuter la synchronisation Bahmni"""
    print("🚀 Démarrage de la synchronisation Bahmni vers HAPI FHIR...")
    
    # Configuration par défaut
    bahmni_url = "http://localhost:8084"
    hapi_url = "http://localhost:8082/fhir"
    username = "admin"  # Utilisateur par défaut Bahmni
    password = "Admin123"  # Mot de passe par défaut Bahmni
    
    # Commande de synchronisation
    cmd = [
        sys.executable, "bahmni_to_fhir.py",
        "--bahmni", bahmni_url,
        "--user", username,
        "--password", password,
        "--hapi", hapi_url,
        "--sync-encounters"
    ]
    
    try:
        print(f"📋 Commande: {' '.join(cmd)}")
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=300)
        
        if result.returncode == 0:
            print("✅ Synchronisation réussie!")
            print("📊 Résultats:")
            print(result.stdout)
            
            # Afficher les statistiques
            try:
                data = json.loads(result.stdout)
                if "synced_patients" in data:
                    count = len(data["synced_patients"])
                    print(f"📈 {count} patients synchronisés depuis Bahmni")
            except json.JSONDecodeError:
                pass
                
        else:
            print("❌ Erreur lors de la synchronisation:")
            print(result.stderr)
            return False
            
    except subprocess.TimeoutExpired:
        print("❌ Timeout: La synchronisation a pris trop de temps")
        return False
    except Exception as e:
        print(f"❌ Erreur inattendue: {e}")
        return False
    
    return True


def show_service_urls():
    """Afficher les URLs des services"""
    print("\n🌐 URLs des services:")
    print("=" * 50)
    print("📊 HAPI FHIR:     http://localhost:8082/fhir")
    print("🏥 Bahmni:        http://localhost:8084/openmrs")
    print("🔄 Bahmni Publisher: http://localhost:5002")
    print("=" * 50)


def main():
    print("🏥 Synchronisation Bahmni vers HAPI FHIR")
    print("=" * 50)
    
    # Vérifier les services
    if not wait_for_services():
        print("\n💡 Conseils:")
        print("- Vérifiez que Docker Compose est démarré: docker compose up -d")
        print("- Attendez que tous les services soient prêts (peut prendre plusieurs minutes)")
        print("- Vérifiez les logs: docker compose logs bahmni")
        return 1
    
    # Afficher les URLs
    show_service_urls()
    
    # Exécuter la synchronisation
    if run_bahmni_sync():
        print("\n🎉 Synchronisation terminée avec succès!")
        print("💡 Vous pouvez maintenant:")
        print("- Consulter les patients dans HAPI FHIR: http://localhost:8082/fhir/Patient")
        print("- Vérifier les observations: http://localhost:8082/fhir/Observation")
        return 0
    else:
        print("\n❌ Échec de la synchronisation")
        return 1


if __name__ == "__main__":
    sys.exit(main())
