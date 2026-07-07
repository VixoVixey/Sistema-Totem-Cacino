# -*- coding: utf-8 -*-
"""
Configuración de la base de datos PostgreSQL con SQLAlchemy.

Este módulo inicializa el motor (Engine) de SQLAlchemy, define el constructor de sesiones
y establece la clase base declarativa para todos los modelos ORM del sistema de Casino.
"""
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base
from .settings import DATABASE_URL, SQLALCHEMY_ECHO

# --- MOTOR DE LA BASE DE DATOS (ENGINE) ---
# Se crea el motor que gestiona la conexión de bajo nivel con PostgreSQL.
# Parámetros de Configuración de Alto Rendimiento:
# - DATABASE_URL: Cadena de conexión obtenida de settings.py.
# - echo: Booleano que define si se imprimen los queries SQL en consola (útil para depurar).
# - pool_pre_ping=True: Realiza una consulta de prueba rápida ('ping') antes de entregar una
#   conexión del pool, previniendo excepciones por conexiones caídas o inactivas.
# - pool_size=10: Número base de conexiones concurrentes mantenidas en el pool de conexiones.
# - max_overflow=20: Número máximo de conexiones adicionales que se pueden abrir temporalmente
#   cuando el pool se llena bajo alta carga.
engine = create_engine(
    DATABASE_URL,
    echo=SQLALCHEMY_ECHO,
    pool_pre_ping=True,
    pool_size=10,
    max_overflow=20
)

# --- FÁBRICA DE SESIONES (SESSIONMAKER) ---
# SessionLocal es una clase factory configurada para instanciar sesiones de base de datos.
# - autocommit=False: Evita que los cambios se guarden automáticamente en cada instrucción,
#   obligando a llamar de forma explícita a 'db.commit()' para mantener la consistencia transaccional.
# - autoflush=False: Previene que SQLAlchemy envíe cambios pendientes al servidor antes de
#   ejecutar una consulta de manera automática, permitiendo un control preciso del estado en memoria.
# - bind=engine: Asocia la sesión con el motor de conexiones PostgreSQL configurado anteriormente.
SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)

# --- CLASE BASE DE MODELOS DECLARATIVOS ---
# Base sirve como superclase para todos nuestros modelos ORM (Administrador, Trabajador, etc.).
# Permite que SQLAlchemy mapee de forma automática nuestras clases a tablas relacionales.
Base = declarative_base()

def get_db():
    """
    Generador de sesiones de base de datos (Context Manager / Dependency).
    
    Este método actúa como un generador que proporciona una sesión limpia en cada llamado.
    Garantiza que la sesión se cierre correctamente al finalizar las operaciones, 
    incluso si se producen errores durante la ejecución del código asociado.
    
    Uso recomendado en código de negocio:
        with get_db() as db:
            # realizar operaciones SQL...
            db.commit()
            
    Retorna:
        SessionLocal: Una sesión activa de base de datos conectada a PostgreSQL.
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def crear_tablas():
    """
    Inicializa la estructura física de la base de datos.
    
    Lee todos los metadatos registrados a través de la clase 'Base' (los modelos ORM importados)
    y crea automáticamente las tablas correspondientes en PostgreSQL si no existen.
    Debe llamarse una sola vez durante el inicio de la aplicación o script de inicialización.
    """
    Base.metadata.create_all(bind=engine)

def eliminar_tablas():
    """
    Elimina por completo la estructura y datos de la base de datos.
    
    ¡ATENCIÓN! Este método es altamente destructivo (ejecuta DROP TABLE de forma masiva) y 
    solo debe ser utilizado en entornos controlados de desarrollo, pruebas unitarias automatizadas 
    o durante procesos de restablecimiento completo del entorno.
    """
    Base.metadata.drop_all(bind=engine)

