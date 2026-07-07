# -*- coding: utf-8 -*-
import pytest
from FrontEnd.login_window import LoginWindow
from FrontEnd.admin_main_window import AdminMainWindow

def test_login_window_inicializacion(qtbot):
    """Prueba que el login administrativo se instancie con sus campos de seguridad vacíos"""
    window = LoginWindow()
    qtbot.addWidget(window)
    
    assert window.windowTitle() == "Casino Salmones Antártica - Login"
    assert window.input_usuario.text() == ""
    assert window.input_password.text() == ""

def test_admin_main_window_inicializacion(qtbot):
    """Prueba que el panel principal de administración cargue todas sus pestañas requeridas"""
    window = AdminMainWindow()
    qtbot.addWidget(window)
    
    # Verificar título del panel
    assert "Casino Salmones Antártica - Administración" in window.windowTitle()
    
    # Verificar presencia de las 4 pestañas requeridas
    assert window.tabs.count() == 4
    assert window.tabs.tabText(0) == "Trabajadores"
    assert window.tabs.tabText(1) == "Centros de Costo (SAP)"
    assert window.tabs.tabText(2) == "Colaciones"
    assert window.tabs.tabText(3) == "Informes de Imputación SAP"

def test_admin_main_window_reportes_ui(qtbot):
    """Verifica que el panel de reportes tenga los calendarios planos estilizados y el botón visible"""
    window = AdminMainWindow()
    qtbot.addWidget(window)
    
    # Activar pestaña de reportes (índice 3)
    window.tabs.setCurrentIndex(3)
    
    # Verificar que los QDateEdits de fechas estén inicializados correctamente
    assert window.fecha_inicio.displayFormat() == "dd-MM-yyyy"
    assert window.fecha_fin.displayFormat() == "dd-MM-yyyy"
    
    # Verificar que el botón "Generar Reporte" esté instanciado y visible
    assert "Generar Reporte" in window.btn_generar_reporte.text()
    assert window.btn_generar_reporte.isEnabled() is True
