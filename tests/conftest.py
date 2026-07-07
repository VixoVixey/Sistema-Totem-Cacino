# -*- coding: utf-8 -*-
import pytest
import sys
import os

# Asegurar ruta raíz del proyecto en el PATH para importaciones locales
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from config.database import engine

@pytest.fixture(scope="session")
def db_engine():
    """Retorna el engine canonical del sistema conectado a PostgreSQL"""
    return engine

@pytest.fixture(scope="function")
def db(db_engine):
    """
    Fixture transaccional para la base de datos de pruebas.
    Crea una transacción limpia por cada test y le hace rollback al finalizar.
    ¡Garantiza que no se contaminen los datos reales de desarrollo!
    """
    from sqlalchemy.orm import sessionmaker
    
    connection = db_engine.connect()
    transaction = connection.begin()
    
    # Crear sesión de prueba enlazada a la conexión transaccional activa
    TestSession = sessionmaker(bind=connection)
    session = TestSession()
    
    # Reemplazar temporalmente SessionLocal por nuestra sesión transaccional para mocks internos
    import config.database
    original_session_local = config.database.SessionLocal
    config.database.SessionLocal = lambda: session
    
    yield session
    
    # Restaurar
    config.database.SessionLocal = original_session_local
    
    session.close()
    transaction.rollback()
    connection.close()
