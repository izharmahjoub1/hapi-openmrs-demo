#!/bin/bash
set -euo pipefail

# Generate OpenMRS runtime properties from env
RTP="/usr/local/tomcat/.OpenMRS/openmrs-runtime.properties"
mkdir -p "$(dirname "$RTP")"

: "${DB_HOST:=openmrs-db}"
: "${DB_PORT:=3306}"
: "${DB_DATABASE:=openmrs}"
: "${DB_USERNAME:=openmrs}"
: "${DB_PASSWORD:=openmrs}"
: "${DB_CREATE_TABLES:=true}"
: "${DB_AUTO_UPDATE:=true}"

cat > "$RTP" <<EOF
connection.url=jdbc:mysql://${DB_HOST}:${DB_PORT}/${DB_DATABASE}?autoReconnect=true&useUnicode=true&characterEncoding=UTF-8&connectionCollation=utf8_general_ci&useSSL=false&allowPublicKeyRetrieval=true
connection.username=${DB_USERNAME}
connection.password=${DB_PASSWORD}
auto_update_database=${DB_AUTO_UPDATE}
create_database_user=${DB_CREATE_TABLES}
module.allow_web_admin=true
EOF

echo "Using runtime properties at $RTP" >&2

# Start Tomcat with configured JAVA_OPTS or defaults
export CATALINA_OPTS="${JAVA_OPTS:-"-Xms2g -Xmx4g -XX:+UseG1GC"}"
exec /usr/local/tomcat/bin/catalina.sh run


