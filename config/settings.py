# -*- coding: utf-8 -*-
"""
Configuración Central del Sistema de Casino.

Este módulo se encarga de cargar y tipificar todas las variables de entorno de la aplicación,
establecer las rutas base para archivos locales (imágenes, logs), definir las credenciales y URLs
de conexión para PostgreSQL, y configurar las variables globales de marca (branding) y registro (logging).
"""
import os
import io
from dotenv import load_dotenv
from .crypto import cifrar_descifrar

# Rutas de archivos de configuración
import sys

# BASE_DIR para assets internos extraídos por PyInstaller (_MEIPASS)
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# APP_DIR para archivos persistentes externos (.env, .env.enc, logs) en el directorio de ejecución del ejecutable
if getattr(sys, 'frozen', False):
    APP_DIR = os.path.dirname(sys.executable)
else:
    APP_DIR = BASE_DIR

ENV_PATH = os.path.join(APP_DIR, '.env')
ENC_ENV_PATH = os.path.join(APP_DIR, '.env.enc')

# 1. Proceso de Cifrado Auto-Sanable al vuelo (Auto-healing encryption)
if os.path.exists(ENV_PATH):
    try:
        # Leer el .env en texto plano
        with open(ENV_PATH, 'r', encoding='utf-8') as f:
            contenido_plano = f.read()
        
        # Cifrar el contenido
        contenido_cifrado = cifrar_descifrar(contenido_plano.encode('utf-8'))
        
        # Guardar el archivo cifrado (.env.enc)
        with open(ENC_ENV_PATH, 'wb') as f_enc:
            f_enc.write(contenido_cifrado)
            
        # Eliminar el .env en texto plano por seguridad
        os.remove(ENV_PATH)
        print("[SEGURIDAD] Archivo .env detectado en texto plano. Cifrado correctamente a .env.enc y original eliminado.")
    except Exception as e:
        print(f"[ERROR SEGURIDAD] No se pudo cifrar el archivo .env: {e}")

# 2. Cargar variables de entorno descifrando en memoria
if os.path.exists(ENC_ENV_PATH):
    try:
        with open(ENC_ENV_PATH, 'rb') as f_enc:
            datos_cifrados = f_enc.read()
        
        # Descifrar en memoria
        datos_planos = cifrar_descifrar(datos_cifrados).decode('utf-8')
        
        # Cargar a variables de entorno usando un stream en memoria (StringIO)
        load_dotenv(stream=io.StringIO(datos_planos))
    except Exception as e:
        print(f"[ERROR SEGURIDAD] No se pudo descifrar o cargar el archivo .env.enc: {e}")
else:
    # Fallback por si no existe ninguno (desarrollo inicial)
    load_dotenv()

# --- CONFIGURACIÓN DE POSTGRESQL ---
# Se leen las credenciales del motor PostgreSQL desde las variables de entorno.
# Se proveen valores por defecto locales ('localhost', puerto 5432, base de datos 'casino_salmones')
# para facilitar el despliegue rápido en entornos de desarrollo.
DB_HOST = os.getenv('DB_HOST', 'localhost')
DB_PORT = int(os.getenv('DB_PORT', 5432))
DB_USER = os.getenv('DB_USER', 'postgres')
DB_PASSWORD = os.getenv('DB_PASSWORD', 'postgres')
DB_NAME = os.getenv('DB_NAME', 'casino_salmones')

# --- URL DE CONEXIÓN ORM ---
# Construcción dinámica de la cadena de conexión estándar (URI) requerida por SQLAlchemy para PostgreSQL.
# Formato: postgresql://usuario:contraseña@host:puerto/nombre_base_de_datos
DATABASE_URL = f'postgresql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}'

# Determina si SQLAlchemy debe imprimir en consola cada consulta SQL generada en tiempo de ejecución.
SQLALCHEMY_ECHO = os.getenv('SQLALCHEMY_ECHO', 'False').lower() == 'true'

# --- CONFIGURACIÓN DE RUTAS DEL SISTEMA ---
# BASE_DIR apunta a la raíz del proyecto ([RUTA_DEL_PROYECTO]).
# Permite construir rutas absolutas e independientes del sistema operativo para carpetas locales.
IMAGES_DIR = os.path.join(BASE_DIR, 'images')
LOGS_DIR = os.path.join(APP_DIR, 'logs')

# --- CONFIGURACIÓN DE MARCA Y LOGOTIPOS (BRANDING) ---
# Permite configurar dinámicamente los recursos gráficos del sistema sin recompilar el código,
# facilitando cambios rápidos de identidad de marca para clientes corporativos.
LOGO_FILENAME = os.getenv('LOGO_FILENAME', 'logo_letters.png')
ICON_FILENAME = os.getenv('ICON_FILENAME', 'logo_fishes.ico')

# --- INICIALIZACIÓN DE CARPETAS DEL SISTEMA ---
# Crea automáticamente los directorios físicos destinados a almacenar logs e imágenes
# previniendo fallos de escritura de archivos (FileNotFoundError) en la primera ejecución.
os.makedirs(IMAGES_DIR, exist_ok=True)
os.makedirs(LOGS_DIR, exist_ok=True)

# --- CONFIGURACIÓN DEL ARCHIVO DE REGISTRO (LOGGING) ---
# Ruta absoluta al archivo físico donde el logger escribirá eventos del sistema y trazas de error.
LOG_FILE = os.path.join(LOGS_DIR, 'sistema.log')
