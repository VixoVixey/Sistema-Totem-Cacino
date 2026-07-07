# -*- coding: utf-8 -*-
import pytest
from PyQt6.QtCore import Qt
from FrontEnd.Teclado_new import TotemApp

def test_kiosk_ui_inicializacion(qtbot):
    """Prueba que la ventana de la aplicación Tótem se inicialice con todos sus widgets básicos"""
    window = TotemApp()
    qtbot.addWidget(window)
    
    # Verificar título de la ventana y modo inicial
    assert "Casino Salmones Antártica" in window.windowTitle()
    assert window.display_rut.text() == ""
    assert window.raw_rut == ""
    assert window.timer_inactividad.isActive() is True

def test_kiosk_ui_teclado_tactil(qtbot):
    """Simula clics en el teclado táctil de la pantalla y verifica el formateador de RUT en tiempo real del Tótem"""
    window = TotemApp()
    qtbot.addWidget(window)
    
    # 1. Simular pulsaciones de teclas táctiles: 2, 1, 3, 7, 8, 0, 2, 6, 3
    window.tecla_presionada('2')
    window.tecla_presionada('1')
    window.tecla_presionada('3')
    window.tecla_presionada('7')
    window.tecla_presionada('8')
    window.tecla_presionada('0')
    window.tecla_presionada('2')
    window.tecla_presionada('6')
    window.tecla_presionada('3')
    
    # El display del Tótem muestra con guion pero sin puntos de miles para legibilidad en pantalla táctil: 21378026-3
    assert window.display_rut.text() == "21378026-3"
    assert window.raw_rut == "213780263"
    
    # 2. Simular tecla retroceder (borrar)
    window.tecla_presionada('⬅')
    assert window.display_rut.text() == "2137802-6"
    assert window.raw_rut == "21378026"

def test_kiosk_ui_procesar_rut_invalido(qtbot):
    """Verifica que al ingresar un RUT inválido y dar Aceptar, se muestre el banner rojo de error"""
    window = TotemApp()
    qtbot.addWidget(window)
    
    # RUT inválido por dígito verificador erróneo
    window.tecla_presionada('2')
    window.tecla_presionada('1')
    window.tecla_presionada('3')
    window.tecla_presionada('7')
    window.tecla_presionada('8')
    window.tecla_presionada('0')
    window.tecla_presionada('2')
    window.tecla_presionada('6')
    window.tecla_presionada('1') # Erróneo (debería ser 3)
    
    # Ejecutar proceso
    window.procesar_aceptar()
    
    # Debe mostrar el banner rojo de error "ERROR: R.U.T. NO VALIDO"
    assert "no valido" in window.label_status.text().lower()
    assert "background-color: #ffebee" in window.label_status.styleSheet()
