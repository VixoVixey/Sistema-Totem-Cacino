# -*- coding: utf-8 -*-
"""
Configuración Alternativa del Sistema.

Este módulo provee configuraciones para entornos alternativos, de prueba o nuevos.
Carga variables de entorno, gestiona las credenciales de PostgreSQL y crea las carpetas
necesarias para logs y recursos multimedia.
"""
import os
from dotenv import load_dotenv

# Cargar variables de entorno del archivo '.env'
load_dotenv()

# --- CONFIGURACIÓN DE POSTGRESQL ---
# Credenciales y servidor de base de datos obtenidos del entorno o configuraciones por defecto.
DB_HOST = os.getenv('DB_HOST', 'localhost')
DB_PORT = int(os.getenv('DB_PORT', 5432))
DB_USER = os.getenv('DB_USER', 'postgres')
DB_PASSWORD = os.getenv('DB_PASSWORD', 'postgres')
DB_NAME = os.getenv('DB_NAME', 'casino_salmones')

# --- URL DE CONEXIÓN POSTGRESQL ---
DATABASE_URL = f'postgresql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}'
SQLALCHEMY_ECHO = os.getenv('SQLALCHEMY_ECHO', 'False').lower() == 'true'

# --- RUTAS DE DIRECTORIOS ---
# Rutas relativas del proyecto resueltas de manera absoluta.
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
IMAGES_DIR = os.path.join(BASE_DIR, 'images')
LOGS_DIR = os.path.join(BASE_DIR, 'logs')

# --- INICIALIZACIÓN DE CARPETAS ---
os.makedirs(IMAGES_DIR, exist_ok=True)
os.makedirs(LOGS_DIR, exist_ok=True)

# --- ARCHIVO DE LOG ---
LOG_FILE = os.path.join(LOGS_DIR, 'sistema.log')

