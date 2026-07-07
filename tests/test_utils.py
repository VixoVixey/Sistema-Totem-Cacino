# -*- coding: utf-8 -*-
import pytest
from utils import validar_rut_chileno, formatear_rut_chileno

def test_validar_rut_chileno_correctos():
    """Valida que los RUTs reales matemáticamente válidos sean aceptados"""
    assert validar_rut_chileno("21.378.026-3") is True
    assert validar_rut_chileno("12.345.678-5") is True
    assert validar_rut_chileno("18.123.456-3") is True
    assert validar_rut_chileno("15.987.654-3") is True
    assert validar_rut_chileno("19.345.678-2") is True
    assert validar_rut_chileno("16.741.852-K") is True
    
    # Pruebas sin formato (crudos)
    assert validar_rut_chileno("213780263") is True
    assert validar_rut_chileno("16741852K") is True
    assert validar_rut_chileno("16741852k") is True  # k minúscula

def test_validar_rut_chileno_incorrectos():
    """Valida que los RUTs falsos o con verificador erróneo sean rechazados"""
    assert validar_rut_chileno("21.378.026-1") is False  # dígito erróneo
    assert validar_rut_chileno("12.345.678-7") is False  # el antiguo RUT semilla erróneo
    assert validar_rut_chileno("18.123.456-1") is False  # el antiguo RUT semilla erróneo
    
    # Casos límite
    assert validar_rut_chileno("") is False
    assert validar_rut_chileno("abc") is False
    assert validar_rut_chileno("123") is False
    assert validar_rut_chileno("123456789012") is False

def test_formatear_rut_chileno():
    """Valida que el formateador agregue puntos y guión correctamente"""
    # RUT crudo de 9 caracteres
    assert formatear_rut_chileno("213780263") == "21.378.026-3"
    
    # RUT crudo con K minúscula
    assert formatear_rut_chileno("16741852k") == "16.741.852-K"
    
    # RUT con menos de 8 caracteres (retorna el mismo valor para evitar roturas)
    assert formatear_rut_chileno("123") == "123"
    
    # RUT ya formateado
    assert formatear_rut_chileno("21.378.026-3") == "21.378.026-3"
