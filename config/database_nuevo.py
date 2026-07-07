# -*- coding: utf-8 -*-
"""
Configuración de la Base de Datos para el Entorno Nuevo/Alternativo.

Este módulo define la configuración de base de datos utilizando 'settings_nuevo.py'.
Permite aislar la configuración de base de datos del casino durante la transición,
migración o para entornos de desarrollo con bases de datos alternativas.
"""
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base
from .settings_nuevo import DATABASE_URL, SQLALCHEMY_ECHO

# --- MOTOR DE LA BASE DE DATOS (ENGINE) ---
# Se crea el motor utilizando la URL configurada en settings_nuevo.py.
# Incluye optimizaciones de pool de conexiones para entornos multitarea o concurrentes.
engine = create_engine(
    DATABASE_URL,
    echo=SQLALCHEMY_ECHO,
    pool_pre_ping=True,
    pool_size=10,
    max_overflow=20
)

# --- FÁBRICA DE SESIONES (SESSIONMAKER) ---
# Instanciador local de sesiones con autocommit y autoflush deshabilitados para control explícito.
SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)

# --- BASE DECLARATIVA ORM ---
# Registro base para los esquemas del modelo alternativo.
Base = declarative_base()

def get_db():
    """
    Generador/Contexto para la obtención de sesiones activas.
    Garantiza la liberación y cierre de conexiones PostgreSQL al finalizar el uso.
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def crear_tablas():
    """
    Crea físicamente el esquema alternativo definido en los modelos en la base de datos configurada.
    """
    Base.metadata.create_all(bind=engine)

def eliminar_tablas():
    """
    Elimina masiva y físicamente el esquema alternativo de la base de datos (Operación Destructiva).
    """
    Base.metadata.drop_all(bind=engine)

