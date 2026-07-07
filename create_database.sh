#!/bin/bash
# Script para crear la base de datos en PostgreSQL
# Ejecutar: bash create_database.sh

echo "🔧 Creando base de datos PostgreSQL..."

# Variables
DB_NAME="casino_salmones"
DB_USER="postgres"
DB_HOST="localhost"

# Crear base de datos
psql -h $DB_HOST -U $DB_USER -tc "SELECT 1 FROM pg_database WHERE datname = '$DB_NAME'" | grep -q 1 || \
psql -h $DB_HOST -U $DB_USER -c "CREATE DATABASE $DB_NAME;"

if [ $? -eq 0 ]; then
    echo "✅ Base de datos '$DB_NAME' creada/verificada"
    echo ""
    echo "⏭️  Siguiente paso: python init_db.py"
else
    echo "❌ Error al crear la base de datos"
    exit 1
fi
