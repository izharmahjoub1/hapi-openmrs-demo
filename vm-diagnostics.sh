#!/bin/bash
# Script de diagnostic pour tester l'état des services sur les VMs

echo "🔍 Diagnostic des Services - Architecture Hajj Workflow"
echo "======================================================"

# Fonction pour tester un service
test_service() {
    local service_name="$1"
    local url="$2"
    local expected_status="$3"
    
    echo -n "🧪 Test $service_name ($url): "
    
    if curl -s -o /dev/null -w "%{http_code}" "$url" | grep -q "$expected_status"; then
        echo "✅ OK"
        return 0
    else
        echo "❌ ÉCHEC"
        return 1
    fi
}

# Fonction pour tester la connectivité réseau
test_network() {
    local target="$1"
    local port="$2"
    local service_name="$3"
    
    echo -n "🌐 Test réseau $service_name ($target:$port): "
    
    if nc -z -w5 "$target" "$port" 2>/dev/null; then
        echo "✅ OK"
        return 0
    else
        echo "❌ ÉCHEC"
        return 1
    fi
}

# Fonction pour vérifier les conteneurs Docker
check_docker_containers() {
    echo "🐳 État des conteneurs Docker:"
    echo "------------------------------"
    
    if command -v docker &> /dev/null; then
        docker ps --format "table {{.Names}}\t{{.Status}}\t{{.Ports}}"
    else
        echo "❌ Docker n'est pas installé"
    fi
}

# Fonction pour vérifier les logs des services
check_service_logs() {
    local service_name="$1"
    local container_name="$2"
    
    echo "📋 Logs récents de $service_name:"
    echo "--------------------------------"
    
    if command -v docker &> /dev/null; then
        docker logs --tail=10 "$container_name" 2>/dev/null || echo "❌ Conteneur $container_name non trouvé"
    else
        echo "❌ Docker n'est pas installé"
    fi
}

# Diagnostic VM5 (OpenMRS & MySQL)
echo ""
echo "🏥 DIAGNOSTIC VM5 (10.0.19.5) - OpenMRS & MySQL"
echo "==============================================="

# Test des services locaux VM5
test_service "OpenMRS" "http://localhost:8080/openmrs" "200"
test_service "MySQL" "http://localhost:3306" "200\|400\|401"
test_service "OpenMRS Publisher" "http://localhost:5001" "200"

# Vérification des conteneurs Docker
check_docker_containers

# Logs des services
check_service_logs "OpenMRS" "openmrs-app"
check_service_logs "MySQL" "openmrs-mysql"
check_service_logs "OpenMRS Publisher" "openmrs-publisher"

# Test de connectivité vers VM6
echo ""
echo "🌐 Test de connectivité vers VM6:"
test_network "10.0.19.6" "8081" "HAPI FHIR MPI"
test_network "10.0.19.6" "5432" "PostgreSQL HAPI"

# Diagnostic VM6 (HAPI FHIR & PostgreSQL & Bahmni)
echo ""
echo "📊 DIAGNOSTIC VM6 (10.0.19.6) - HAPI FHIR & PostgreSQL & Bahmni"
echo "==============================================================="

# Test des services locaux VM6
test_service "HAPI FHIR MPI" "http://localhost:8081/fhir/metadata" "200"
test_service "Bahmni" "http://localhost:8080/openmrs" "200"
test_service "PostgreSQL HAPI" "http://localhost:5432" "200\|400\|401"
test_service "PostgreSQL Bahmni" "http://localhost:5433" "200\|400\|401"
test_service "Bahmni Publisher" "http://localhost:5002" "200"

# Vérification des conteneurs Docker
check_docker_containers

# Logs des services
check_service_logs "HAPI FHIR MPI" "hapi-fhir-mpi"
check_service_logs "Bahmni" "bahmni-app"
check_service_logs "PostgreSQL HAPI" "postgres-hapi"
check_service_logs "PostgreSQL Bahmni" "postgres-bahmni"
check_service_logs "Bahmni Publisher" "bahmni-publisher"

# Test de connectivité vers VM5
echo ""
echo "🌐 Test de connectivité vers VM5:"
test_network "10.0.19.5" "8080" "OpenMRS"
test_network "10.0.19.5" "3306" "MySQL"

# Résumé des services
echo ""
echo "📊 RÉSUMÉ DES SERVICES"
echo "======================"

services=(
    "VM5:OpenMRS:http://10.0.19.5:8080/openmrs"
    "VM5:MySQL:10.0.19.5:3306"
    "VM5:OpenMRS Publisher:http://10.0.19.5:5001"
    "VM6:HAPI FHIR MPI:http://10.0.19.6:8081/fhir"
    "VM6:Bahmni:http://10.0.19.6:8080/openmrs"
    "VM6:PostgreSQL HAPI:10.0.19.6:5432"
    "VM6:PostgreSQL Bahmni:10.0.19.6:5433"
    "VM6:Bahmni Publisher:http://10.0.19.6:5002"
)

echo "Service\t\t\t\t\tStatus"
echo "----------------------------------------"

for service in "${services[@]}"; do
    IFS=':' read -r vm name url <<< "$service"
    echo -n "$vm:$name\t\t"
    
    if [[ "$url" =~ ^http ]]; then
        if curl -s -o /dev/null -w "%{http_code}" "$url" | grep -q "200"; then
            echo "✅ OK"
        else
            echo "❌ ÉCHEC"
        fi
    else
        IFS=':' read -r host port <<< "$url"
        if nc -z -w5 "$host" "$port" 2>/dev/null; then
            echo "✅ OK"
        else
            echo "❌ ÉCHEC"
        fi
    fi
done

echo ""
echo "🔧 COMMANDES UTILES"
echo "==================="
echo "Pour redémarrer les services sur VM5:"
echo "  cd /opt/hajj-workflow/vm5 && docker compose restart"
echo ""
echo "Pour redémarrer les services sur VM6:"
echo "  cd /opt/hajj-workflow/vm6 && docker compose restart"
echo ""
echo "Pour voir les logs en temps réel:"
echo "  docker compose logs -f"
echo ""
echo "Pour tester la synchronisation Bahmni:"
echo "  python3 scripts/bahmni_to_fhir.py --bahmni http://localhost:8080 --user admin --password Admin123 --hapi http://10.0.19.6:8081/fhir"
