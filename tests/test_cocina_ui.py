# -*- coding: utf-8 -*-
import pytest
from PyQt6.QtCore import Qt
from main_cocina import LoginCocinaWindow
from FrontEnd.cocina_main_window import CocinaMainWindow

def test_login_cocina_window_inicializacion(qtbot):
    """Verifica que la ventana de Login de Cocina se inicialice correctamente."""
    window = LoginCocinaWindow()
    qtbot.addWidget(window)
    
    assert "Acceso Cocina" in window.windowTitle()
    assert window.input_usuario.text() == ""
    assert window.input_password.text() == ""

def test_login_cocina_credenciales_invalidas(qtbot):
    """Verifica que credenciales incorrectas limpien los inputs y no acepten el diálogo."""
    window = LoginCocinaWindow()
    qtbot.addWidget(window)
    
    # Rellenar datos incorrectos
    window.input_usuario.setText("incorrecto")
    window.input_password.setText("clave_erronea")
    
    # Ejecutar la validación (usando mock de QMessageBox para evitar bloquear)
    # qtbot no requiere mock si no interactuamos con diálogos bloqueantes directamente, 
    # pero llamamos al método y validamos que la password se limpie
    window.autenticar()
    
    assert window.input_password.text() == ""
    assert window.result() == 0  # No aceptado

def test_cocina_main_window_inicializacion(qtbot):
    """Prueba que la ventana de Cocina se inicialice con todos sus widgets básicos."""
    window = CocinaMainWindow()
    qtbot.addWidget(window)
    
    assert "Módulo de Cocina" in window.windowTitle()
    assert window.input_buscar.placeholderText() == "Buscar por RUT, Nombre o Apellido..."
    assert window.tabla_trabajadores.columnCount() == 4
    
    # Las columnas correctas
    headers = [window.tabla_trabajadores.horizontalHeaderItem(i).text() for i in range(4)]
    assert "R.U.T" in headers
    assert "Nombre Trabajador" in headers
    assert "Área / Centro de Costo" in headers
    assert "¿RETIRÓ VALE HOY?" in headers
