# -*- coding: utf-8 -*-
"""
Ventana Principal de Administración (Casino & SAP).

Contiene paneles interactivos para el mantenimiento CRUD de Trabajadores,
Centros de Costo (SAP), Colaciones, y la generación de informes consolidados de imputación contable
con exportación directa a planillas Excel para su carga en SAP Logon.
"""
import sys
import os
import pandas as pd
from datetime import datetime, date

from PyQt6.QtWidgets import (QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, 
                              QTabWidget, QTableWidget, QTableWidgetItem, QLabel, 
                              QLineEdit, QPushButton, QComboBox, QDateEdit, 
                              QFormLayout, QDialog, QMessageBox, QFileDialog, 
                              QHeaderView, QFrame, QAbstractItemView)
from PyQt6.QtCore import Qt, QDate
from PyQt6.QtGui import QFont, QIcon, QColor, QPixmap

# Configurar ruta raíz para importación local
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from config.database import SessionLocal
from database.trabajador_repo import TrabajadorRepository
from database.area_repo import AreaRepository
from database.colacion_repo import ColacionRepository
from database.vale_repo import ValeRepository
from utils import validar_rut_chileno, formatear_rut_chileno, get_logger
from models import Pertenece
from config import settings

logger = get_logger(__name__)

# --- HOJA DE ESTILOS PREMIUM PARA LA ADMINISTRACIÓN (QSS) ---
# Define la paleta de colores corporativos en modo oscuro "Twilight Dark Slate Blue"
# con indicadores de estado brillantes, botones planos y estilos de tablas premium.
ESTILO_ADMIN = """
    QMainWindow {
        background-color: #0f172a; /* Twilight Dark slate blue */
    }
    
    QDialog {
        background-color: #0f172a;
        color: #f1f5f9;
        border: 2px solid #38bdf8;
        border-radius: 8px;
    }
    
    QLabel {
        color: #cbd5e1;
        font-family: 'Segoe UI', Arial, sans-serif;
        border: none;
        background-color: transparent;
    }
    
    /* Pestañas */
    QTabWidget::panel {
        border: 1px solid #334155;
        background-color: #1e293b;
        border-bottom-left-radius: 12px;
        border-bottom-right-radius: 12px;
        border-top-right-radius: 12px;
    }
    
    QWidget#tab_trabajadores, QWidget#tab_areas, QWidget#tab_colaciones, QWidget#tab_reportes {
        background-color: #1e293b;
    }
    
    QTabBar::tab {
        background-color: #0f172a;
        color: #94a3b8;
        border: 1px solid #334155;
        border-bottom-color: none;
        border-top-left-radius: 8px;
        border-top-right-radius: 8px;
        padding: 14px 28px;
        font-size: 13px;
        font-weight: bold;
        margin-right: 4px;
    }
    
    QTabBar::tab:hover {
        background-color: #1e293b;
        color: #f1f5f9;
    }
    
    QTabBar::tab:selected {
        background-color: #1e293b;
        color: #38bdf8; /* sky blue accent */
        border-bottom-color: #1e293b;
        border-top: 3px solid #38bdf8; /* Glowing sky blue indicator */
    }
    
    /* Tablas en Dark Mode */
    QTableWidget {
        border: 1px solid #334155;
        background-color: #0f172a; /* Slate 950 */
        gridline-color: #1e293b;
        font-family: 'Segoe UI', Arial, sans-serif;
        font-size: 13px;
        color: #cbd5e1;
        selection-background-color: #0284c7; /* Sky blue selection */
        selection-color: #ffffff;
        border-radius: 6px;
    }
    
    QTableWidget::item {
        padding: 10px;
    }
    
    QTableWidget::item:hover {
        background-color: #1e293b; /* Soft row hover */
    }
    
    QHeaderView::section {
        background-color: #1e293b;
        color: #94a3b8;
        padding: 10px;
        font-weight: bold;
        font-size: 12px;
        border: none;
        border-bottom: 2px solid #334155;
        border-right: 1px solid #334155;
    }
    
    /* Botones */
    QPushButton {
        background-color: #0284c7; /* Sky blue primary */
        color: #ffffff;
        border: none;
        border-radius: 6px;
        padding: 12px 24px;
        font-size: 13px;
        font-weight: bold;
        font-family: 'Segoe UI', Arial, sans-serif;
    }
    
    QPushButton:hover {
        background-color: #0ea5e9;
    }
    
    QPushButton:pressed {
        background-color: #0369a1;
    }
    
    QPushButton#btn_danger {
        background-color: #ef4444; /* Vivid red */
        color: white;
    }
    
    QPushButton#btn_danger:hover {
        background-color: #f87171;
    }
    
    QPushButton#btn_danger:pressed {
        background-color: #dc2626;
    }
    
    QPushButton#btn_success {
        background-color: #10b981; /* Flat emerald */
        color: white;
    }
    
    QPushButton#btn_success:hover {
        background-color: #34d399;
    }
    
    QPushButton#btn_success:pressed {
        background-color: #059669;
    }
    
    /* Inputs y Controles en Dark Mode */
    QLineEdit, QComboBox, QDateEdit {
        border: 1px solid #475569;
        border-radius: 6px;
        padding: 10px;
        font-size: 13px;
        background-color: #0f172a;
        color: #f8fafc;
    }
    
    QLineEdit:focus, QComboBox:focus, QDateEdit:focus {
        border-color: #38bdf8; /* Glowing focus */
        background-color: #1e293b;
    }
    
    QComboBox QAbstractItemView {
        background-color: #0f172a;
        color: #cbd5e1;
        selection-background-color: #0284c7;
        selection-color: #ffffff;
        outline: 0px;
        border: 1px solid #475569;
    }
    
    /* QMessageBox Styling (Para corregir contrastes y bordes) */
    QMessageBox {
        background-color: #1e293b;
        border: 2px solid #38bdf8;
        border-radius: 12px;
    }
    
    QMessageBox QLabel {
        color: #f1f5f9;
        font-size: 14px;
        font-family: 'Segoe UI', Arial, sans-serif;
    }
    
    QMessageBox QPushButton {
        background-color: #0284c7;
        color: #ffffff;
        border: none;
        border-radius: 6px;
        padding: 8px 20px;
        font-size: 13px;
        font-weight: bold;
        min-width: 90px;
    }
    
    QMessageBox QPushButton:hover {
        background-color: #0ea5e9;
    }
    
    QMessageBox QPushButton:pressed {
        background-color: #0369a1;
    }
    
    /* QDateEdit Calendario emergente de alta gama */
    QCalendarWidget {
        background-color: #0f172a;
        border: 2px solid #38bdf8;
        border-radius: 8px;
    }
    
    QCalendarWidget QWidget#qt_calendar_navigationbar {
        background-color: #1e293b;
        border-top-left-radius: 6px;
        border-top-right-radius: 6px;
    }
    
    QCalendarWidget QWidget#qt_calendar_navigationbar QLabel {
        color: #ffffff;
        font-weight: bold;
        font-size: 13px;
    }
    
    QCalendarWidget QToolButton {
        color: #38bdf8;
        background-color: transparent;
        border: none;
        border-radius: 4px;
    }
    QCalendarWidget QToolButton:hover {
        background-color: #334155;
    }
    
    QCalendarWidget QTableView {
        background-color: #0f172a;
        color: #cbd5e1;
        selection-background-color: #0284c7;
        selection-color: #ffffff;
        gridline-color: #1e293b;
    }
"""

class AdminMainWindow(QMainWindow):
    """
    Ventana principal de administración en PyQt6.
    
    Integra un banner de encabezado adaptativo y maneja de forma centralizada 
    el ciclo de vida de los datos del casino mediante pestañas de mantenimiento CRUD 
    y reportabilidad gerencial.
    """
    def __init__(self, admin_usuario=None):
        """
        Inicializa la ventana, guardando la referencia del usuario administrador actual
        e instanciando la interfaz gráfica de usuario.
        """
        super().__init__()
        self.admin_usuario = admin_usuario
        self.setWindowTitle(f"Casino Salmones Antártica - Administración (SAP Logon Link)")
        self.setStyleSheet(ESTILO_ADMIN)
        self.setMinimumSize(1200, 750)
        
        # --- CARGAR EL ICONO DE LA VENTANA (COMPATIBILIDAD CON PYINSTALLER) ---
        if getattr(sys, 'frozen', False) and hasattr(sys, '_MEIPASS'):
            ruta_base = sys._MEIPASS
        else:
            ruta_base = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
            
        ruta_icon = os.path.join(ruta_base, "images", settings.ICON_FILENAME)
        if os.path.exists(ruta_icon):
            self.setWindowIcon(QIcon(ruta_icon))
        
        self.initUI()
        
    def initUI(self):
        """
        Construye y dispone jerárquicamente todos los componentes del panel.
        
        Incluye:
            - Header Frame: Logotipo corporativo e información del administrador.
            - QTabWidget: Contenedor principal de pestañas.
        """
        # Widget Central
        self.central_widget = QWidget()
        self.setCentralWidget(self.central_widget)
        
        # Layout Principal
        self.layout_principal = QVBoxLayout(self.central_widget)
        self.layout_principal.setContentsMargins(20, 20, 20, 20)
        self.layout_principal.setSpacing(15)
        
        # --- HEADER BANNER ---
        self.header_frame = QFrame()
        self.header_frame.setObjectName("header_frame")
        self.header_frame.setStyleSheet("QFrame#header_frame { background-color: #1e293b; border: 1px solid #334155; border-radius: 8px; }")
        self.header_layout = QHBoxLayout(self.header_frame)
        self.header_layout.setContentsMargins(20, 12, 20, 12)
        
        # Logo de Salmones Antártica en el Header
        self.logo_label = QLabel()
        if getattr(sys, 'frozen', False) and hasattr(sys, '_MEIPASS'):
            ruta_base = sys._MEIPASS
        else:
            ruta_base = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
            
        ruta_logo = os.path.join(ruta_base, "images", settings.LOGO_FILENAME)
        if os.path.exists(ruta_logo):
            pixmap = QPixmap(ruta_logo)
            pixmap_scaled = pixmap.scaledToHeight(35, Qt.TransformationMode.SmoothTransformation)
            self.logo_label.setPixmap(pixmap_scaled)
            self.logo_label.setFixedSize(pixmap_scaled.size())
        else:
            self.logo_label.setText("SALMONES ANTÁRTICA")
            self.logo_label.setFont(QFont("Segoe UI", 16, QFont.Weight.Bold))
            self.logo_label.setStyleSheet("color: #ffffff;")
        self.header_layout.addWidget(self.logo_label)
        
        # Separador vertical estético
        separador = QLabel("|")
        separador.setFont(QFont("Segoe UI", 16))
        separador.setStyleSheet("color: #334155; margin-left: 10px; margin-right: 10px;")
        self.header_layout.addWidget(separador)
        
        # Título del Sistema
        self.header_title = QLabel("SISTEMA DE ADMINISTRACIÓN")
        self.header_title.setFont(QFont("Segoe UI", 16, QFont.Weight.Bold))
        self.header_title.setStyleSheet("color: #94a3b8;")
        self.header_layout.addWidget(self.header_title)
        
        self.header_layout.addStretch()
        
        # Información del Administrador Conectado
        if self.admin_usuario:
            self.admin_info = QLabel(f"Usuario: {self.admin_usuario.nombre}")
            self.admin_info.setFont(QFont("Segoe UI", 11, QFont.Weight.Bold))
            self.admin_info.setStyleSheet("color: #38bdf8;")
            self.admin_info.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
            self.header_layout.addWidget(self.admin_info)
            
        self.layout_principal.addWidget(self.header_frame)
        
        # --- TAB CONTAINER (CONTENEDOR DE PESTAÑAS) ---
        self.tabs = QTabWidget()
        self.layout_principal.addWidget(self.tabs)
        
        # Inicializar Pestañas
        self.tab_trabajadores = QWidget()
        self.tab_trabajadores.setObjectName("tab_trabajadores")
        self.tab_areas = QWidget()
        self.tab_areas.setObjectName("tab_areas")
        self.tab_colaciones = QWidget()
        self.tab_colaciones.setObjectName("tab_colaciones")
        self.tab_reportes = QWidget()
        self.tab_reportes.setObjectName("tab_reportes")
        
        self.tabs.addTab(self.tab_trabajadores, "Trabajadores")
        self.tabs.addTab(self.tab_areas, "Centros de Costo (SAP)")
        self.tabs.addTab(self.tab_colaciones, "Colaciones")
        self.tabs.addTab(self.tab_reportes, "Informes de Imputación SAP")
        
        # Configurar de manera modular cada pestaña
        self.setup_tab_trabajadores()
        self.setup_tab_areas()
        self.setup_tab_colaciones()
        self.setup_tab_reportes()

    # =========================================================================
    # TAB: TRABAJADORES (CRUD)
    # =========================================================================
    def setup_tab_trabajadores(self):
        """
        Configura la pestaña de administración de Trabajadores.
        
        Incluye barra de búsqueda con auto-filtrado dinámico e interactivo, tabla con 
        detección de doble-clic para modificar, y opciones de activación lógica rápido.
        """
        layout = QVBoxLayout(self.tab_trabajadores)
        layout.setContentsMargins(15, 15, 15, 15)
        layout.setSpacing(10)
        
        # Barra superior (Filtros y Búsqueda)
        barra_busqueda = QHBoxLayout()
        label_buscar = QLabel("Buscar Trabajador:")
        label_buscar.setFont(QFont("Arial", 11, QFont.Weight.Bold))
        self.input_buscar_trabajador = QLineEdit()
        self.input_buscar_trabajador.setPlaceholderText("Buscar por RUT, Nombre o Apellidos...")
        # Auto-búsqueda interactiva conforme escribe el usuario
        self.input_buscar_trabajador.textChanged.connect(self.cargar_trabajadores)
        
        btn_nuevo = QPushButton("➕ Nuevo Trabajador")
        btn_nuevo.setObjectName("btn_success")
        btn_nuevo.clicked.connect(self.abrir_dialogo_trabajador)
        
        barra_busqueda.addWidget(label_buscar)
        barra_busqueda.addWidget(self.input_buscar_trabajador)
        barra_busqueda.addWidget(btn_nuevo)
        layout.addLayout(barra_busqueda)
        
        # Tabla de Visualización
        self.tabla_trabajadores = QTableWidget()
        self.tabla_trabajadores.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.tabla_trabajadores.setColumnCount(6)
        self.tabla_trabajadores.setHorizontalHeaderLabels([
            "R.U.T", "Nombres", "Apellido Paterno", "Apellido Materno", "Centro de Costo (SAP)", "Estado"
        ])
        self.tabla_trabajadores.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.tabla_trabajadores.verticalHeader().setDefaultSectionSize(40)
        self.tabla_trabajadores.verticalHeader().setVisible(False)
        self.tabla_trabajadores.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.tabla_trabajadores.setSelectionMode(QTableWidget.SelectionMode.SingleSelection)
        # Evento doble-clic para editar de forma directa
        self.tabla_trabajadores.doubleClicked.connect(self.abrir_dialogo_trabajador_editar)
        layout.addWidget(self.tabla_trabajadores)
        
        # Botones de Acción inferior
        barra_acciones = QHBoxLayout()
        self.btn_editar_trabajador = QPushButton("✏️ Editar Seleccionado")
        self.btn_editar_trabajador.clicked.connect(self.abrir_dialogo_trabajador_editar)
        
        self.btn_cambiar_estado_trabajador = QPushButton("🔒 Activar / Desactivar")
        self.btn_cambiar_estado_trabajador.setObjectName("btn_danger")
        self.btn_cambiar_estado_trabajador.clicked.connect(self.cambiar_estado_trabajador)
        
        barra_acciones.addWidget(self.btn_editar_trabajador)
        barra_acciones.addWidget(self.btn_cambiar_estado_trabajador)
        barra_acciones.addStretch()
        layout.addLayout(barra_acciones)
        
        # Cargar los datos iniciales
        self.cargar_trabajadores()
        
    def cargar_trabajadores(self):
        """
        Realiza la consulta en la base de datos PostgreSQL utilizando el filtro
        de búsqueda de texto y dibuja las celdas de la tabla con estilos de color condicionales.
        """
        db = SessionLocal()
        query = self.input_buscar_trabajador.text().strip()
        
        try:
            resultados = TrabajadorRepository.buscar_por_filtro(db, query)
            self.tabla_trabajadores.setRowCount(len(resultados))
            
            for index, (trabajador, area) in enumerate(resultados):
                item_rut = QTableWidgetItem(trabajador.rut)
                item_nombres = QTableWidgetItem(trabajador.nombres)
                item_ap_p = QTableWidgetItem(trabajador.apellido_p)
                item_ap_m = QTableWidgetItem(trabajador.apellido_m)
                
                area_nombre = f"{area.nombre} ({area.centro})" if area else "Sin Asignar"
                item_area = QTableWidgetItem(area_nombre)
                
                estado_str = "ACTIVO" if trabajador.estado == 1 else "INACTIVO"
                item_estado = QTableWidgetItem(estado_str)
                
                # Resalte cromático de estado (Verde = Activo, Rojo = Bloqueado/Inactivo)
                if trabajador.estado == 1:
                    item_estado.setForeground(QColor("#2e7d32"))
                else:
                    item_estado.setForeground(QColor("#c62828"))
                    
                self.tabla_trabajadores.setItem(index, 0, item_rut)
                self.tabla_trabajadores.setItem(index, 1, item_nombres)
                self.tabla_trabajadores.setItem(index, 2, item_ap_p)
                self.tabla_trabajadores.setItem(index, 3, item_ap_m)
                self.tabla_trabajadores.setItem(index, 4, item_area)
                self.tabla_trabajadores.setItem(index, 5, item_estado)
                
        except Exception as e:
            logger.error(f"Error cargando trabajadores: {e}")
        finally:
            db.close()
 
    def abrir_dialogo_trabajador(self):
        """Abre el diálogo para registrar un nuevo empleado."""
        dialog = TrabajadorDialog(self)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            self.cargar_trabajadores()
            
    def abrir_dialogo_trabajador_editar(self):
        """Recupera la fila seleccionada y abre el diálogo en modo edición (RUT de sólo lectura)."""
        fila_sel = self.tabla_trabajadores.currentRow()
        if fila_sel < 0:
            QMessageBox.warning(self, "Advertencia", "Seleccione un trabajador de la tabla")
            return
            
        rut = self.tabla_trabajadores.item(fila_sel, 0).text()
        dialog = TrabajadorDialog(self, trabajador_rut=rut)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            self.cargar_trabajadores()
 
    def cambiar_estado_trabajador(self):
        """Modifica de forma lógica el estado activo/inactivo (Soft delete / restoration)."""
        fila_sel = self.tabla_trabajadores.currentRow()
        if fila_sel < 0:
            QMessageBox.warning(self, "Advertencia", "Seleccione un trabajador de la tabla")
            return
            
        rut = self.tabla_trabajadores.item(fila_sel, 0).text()
        estado_actual = self.tabla_trabajadores.item(fila_sel, 5).text()
        
        db = SessionLocal()
        try:
            if estado_actual == "ACTIVO":
                TrabajadorRepository.desactivar_trabajador(db, rut)
                QMessageBox.information(self, "Exito", "Trabajador desactivado correctamente")
            else:
                TrabajadorRepository.activar_trabajador(db, rut)
                QMessageBox.information(self, "Exito", "Trabajador activado correctamente")
            self.cargar_trabajadores()
        except Exception as e:
            QMessageBox.critical(self, "Error", f"No se pudo cambiar el estado: {e}")
        finally:
            db.close()
 
    # =========================================================================
    # TAB: CENTROS DE COSTO SAP (CRUD)
    # =========================================================================
    def setup_tab_areas(self):
        """
        Configura la pestaña de Centros de Costo (SAP).
        
        Muestra la imputación contable específica para cada división de la empresa:
        Cuenta contable, Centro de Costo, y CEBE (Centro de Beneficios).
        """
        layout = QVBoxLayout(self.tab_areas)
        layout.setContentsMargins(15, 15, 15, 15)
        layout.setSpacing(10)
        
        # Barra superior
        barra_busqueda = QHBoxLayout()
        label_buscar = QLabel("Buscar Centro de Costo:")
        label_buscar.setFont(QFont("Arial", 11, QFont.Weight.Bold))
        self.input_buscar_area = QLineEdit()
        self.input_buscar_area.setPlaceholderText("Buscar por detalle o código de SAP...")
        self.input_buscar_area.textChanged.connect(self.cargar_areas)
        
        btn_nuevo = QPushButton("➕ Nuevo Centro Costo SAP")
        btn_nuevo.setObjectName("btn_success")
        btn_nuevo.clicked.connect(self.abrir_dialogo_area)
        
        barra_busqueda.addWidget(label_buscar)
        barra_busqueda.addWidget(self.input_buscar_area)
        barra_busqueda.addWidget(btn_nuevo)
        layout.addLayout(barra_busqueda)
        
        # Tabla Áreas SAP
        self.tabla_areas = QTableWidget()
        self.tabla_areas.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.tabla_areas.setColumnCount(7)
        self.tabla_areas.setHorizontalHeaderLabels([
            "Código ID", "Detalle / Nombre Completo", "Cuenta Contable SAP", "Centro Costo SAP", "CEBE SAP", "Código SAP", "Estado"
        ])
        self.tabla_areas.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.tabla_areas.verticalHeader().setDefaultSectionSize(40)
        self.tabla_areas.verticalHeader().setVisible(False)
        self.tabla_areas.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.tabla_areas.setSelectionMode(QTableWidget.SelectionMode.SingleSelection)
        self.tabla_areas.doubleClicked.connect(self.abrir_dialogo_area_editar)
        layout.addWidget(self.tabla_areas)
        
        # Acciones inferior
        barra_acciones = QHBoxLayout()
        self.btn_editar_area = QPushButton("✏️ Editar Seleccionado")
        self.btn_editar_area.clicked.connect(self.abrir_dialogo_area_editar)
        
        self.btn_cambiar_estado_area = QPushButton("🔒 Activar / Desactivar")
        self.btn_cambiar_estado_area.setObjectName("btn_danger")
        self.btn_cambiar_estado_area.clicked.connect(self.cambiar_estado_area)
        
        barra_acciones.addWidget(self.btn_editar_area)
        barra_acciones.addWidget(self.btn_cambiar_estado_area)
        barra_acciones.addStretch()
        layout.addLayout(barra_acciones)
        
        self.cargar_areas()
        
    def cargar_areas(self):
        """Consulta y actualiza la lista visual de centros de costo SAP."""
        db = SessionLocal()
        query = self.input_buscar_area.text().strip()
        
        try:
            resultados = AreaRepository.buscar_por_detalle(db, query)
            self.tabla_areas.setRowCount(len(resultados))
            
            for index, area in enumerate(resultados):
                item_id = QTableWidgetItem(str(area.codigo_a))
                item_detalle = QTableWidgetItem(area.detalle)
                item_cuenta = QTableWidgetItem(str(area.cuenta))
                item_centro = QTableWidgetItem(area.centro)
                item_cebe = QTableWidgetItem(area.cebe)
                item_nombre = QTableWidgetItem(area.nombre or "")
                
                estado_str = "ACTIVO" if area.estado == 1 else "INACTIVO"
                item_estado = QTableWidgetItem(estado_str)
                
                if area.estado == 1:
                    item_estado.setForeground(QColor("#2e7d32"))
                else:
                    item_estado.setForeground(QColor("#c62828"))
                    
                self.tabla_areas.setItem(index, 0, item_id)
                self.tabla_areas.setItem(index, 1, item_detalle)
                self.tabla_areas.setItem(index, 2, item_cuenta)
                self.tabla_areas.setItem(index, 3, item_centro)
                self.tabla_areas.setItem(index, 4, item_cebe)
                self.tabla_areas.setItem(index, 5, item_nombre)
                self.tabla_areas.setItem(index, 6, item_estado)
                
        except Exception as e:
            logger.error(f"Error cargando areas: {e}")
        finally:
            db.close()
 
    def abrir_dialogo_area(self):
        """Abre diálogo para la creación de un área contable."""
        dialog = AreaDialog(self)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            self.cargar_areas()
            self.cargar_trabajadores()  # Refresca combobox de dependencias
 
    def abrir_dialogo_area_editar(self):
        """Abre diálogo para editar un área contable."""
        fila_sel = self.tabla_areas.currentRow()
        if fila_sel < 0:
            QMessageBox.warning(self, "Advertencia", "Seleccione un centro de costo de la tabla")
            return
            
        codigo_a = int(self.tabla_areas.item(fila_sel, 0).text())
        dialog = AreaDialog(self, area_codigo=codigo_a)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            self.cargar_areas()
            self.cargar_trabajadores()
 
    def cambiar_estado_area(self):
        """Activa o desactiva de forma lógica el área SAP en la base de datos."""
        fila_sel = self.tabla_areas.currentRow()
        if fila_sel < 0:
            QMessageBox.warning(self, "Advertencia", "Seleccione un centro de costo de la tabla")
            return
            
        codigo_a = int(self.tabla_areas.item(fila_sel, 0).text())
        estado_actual = self.tabla_areas.item(fila_sel, 6).text()
        
        db = SessionLocal()
        try:
            nuevo_estado = 0 if estado_actual == "ACTIVO" else 1
            AreaRepository.cambiar_estado(db, codigo_a, nuevo_estado)
            QMessageBox.information(self, "Exito", "Estado del centro de costo actualizado")
            self.cargar_areas()
        except Exception as e:
            QMessageBox.critical(self, "Error", f"No se pudo cambiar el estado: {e}")
        finally:
            db.close()
 
    # =========================================================================
    # TAB: COLACIONES (CRUD)
    # =========================================================================
    def setup_tab_colaciones(self):
        """Configura la pestaña de menúes y servicios de colaciones del casino."""
        layout = QVBoxLayout(self.tab_colaciones)
        layout.setContentsMargins(15, 15, 15, 15)
        layout.setSpacing(10)
        
        # Barra superior
        barra_acciones = QHBoxLayout()
        btn_nuevo = QPushButton("➕ Nueva Colación")
        btn_nuevo.setObjectName("btn_success")
        btn_nuevo.clicked.connect(self.abrir_dialogo_colacion)
        barra_acciones.addWidget(btn_nuevo)
        barra_acciones.addStretch()
        layout.addLayout(barra_acciones)
        
        # Tabla
        self.tabla_colaciones = QTableWidget()
        self.tabla_colaciones.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.tabla_colaciones.setColumnCount(4)
        self.tabla_colaciones.setHorizontalHeaderLabels([
            "Código ID", "Descripción del Servicio", "Monto / Valor ($)", "Estado"
        ])
        self.tabla_colaciones.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.tabla_colaciones.verticalHeader().setDefaultSectionSize(40)
        self.tabla_colaciones.verticalHeader().setVisible(False)
        self.tabla_colaciones.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.tabla_colaciones.setSelectionMode(QTableWidget.SelectionMode.SingleSelection)
        self.tabla_colaciones.doubleClicked.connect(self.abrir_dialogo_colacion_editar)
        layout.addWidget(self.tabla_colaciones)
        
        # Acciones inferior
        barra_acciones_inf = QHBoxLayout()
        self.btn_editar_colacion = QPushButton("✏️ Editar Seleccionado")
        self.btn_editar_colacion.clicked.connect(self.abrir_dialogo_colacion_editar)
        
        self.btn_cambiar_estado_colacion = QPushButton("🔒 Activar / Desactivar")
        self.btn_cambiar_estado_colacion.setObjectName("btn_danger")
        self.btn_cambiar_estado_colacion.clicked.connect(self.cambiar_estado_colacion)
        
        barra_acciones_inf.addWidget(self.btn_editar_colacion)
        barra_acciones_inf.addWidget(self.btn_cambiar_estado_colacion)
        barra_acciones_inf.addStretch()
        layout.addLayout(barra_acciones_inf)
        
        self.cargar_colaciones()
        
    def cargar_colaciones(self):
        """Consulta y actualiza la lista visual de colaciones cargadas en BD."""
        db = SessionLocal()
        try:
            resultados = ColacionRepository.listar_todas(db)
            self.tabla_colaciones.setRowCount(len(resultados))
            
            for index, col in enumerate(resultados):
                item_id = QTableWidgetItem(str(col.codigo_c))
                item_desc = QTableWidgetItem(col.descripcion)
                item_monto = QTableWidgetItem(f"${col.monto:,}")
                
                estado_str = "ACTIVO" if col.estado == 1 else "INACTIVO"
                item_estado = QTableWidgetItem(estado_str)
                
                if col.estado == 1:
                    item_estado.setForeground(QColor("#2e7d32"))
                else:
                    item_estado.setForeground(QColor("#c62828"))
                    
                self.tabla_colaciones.setItem(index, 0, item_id)
                self.tabla_colaciones.setItem(index, 1, item_desc)
                self.tabla_colaciones.setItem(index, 2, item_monto)
                self.tabla_colaciones.setItem(index, 3, item_estado)
                
        except Exception as e:
            logger.error(f"Error cargando colaciones: {e}")
        finally:
            db.close()
 
    def abrir_dialogo_colacion(self):
        """Diálogo de creación para un nuevo menú de colación."""
        dialog = ColacionDialog(self)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            self.cargar_colaciones()
 
    def abrir_dialogo_colacion_editar(self):
        """Diálogo de edición para una colación seleccionada."""
        fila_sel = self.tabla_colaciones.currentRow()
        if fila_sel < 0:
            QMessageBox.warning(self, "Advertencia", "Seleccione una colacion de la tabla")
            return
            
        codigo_c = int(self.tabla_colaciones.item(fila_sel, 0).text())
        dialog = ColacionDialog(self, colacion_codigo=codigo_c)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            self.cargar_colaciones()
 
    def cambiar_estado_colacion(self):
        """Habilitación o inhabilitación lógica de un menú de colaciones."""
        fila_sel = self.tabla_colaciones.currentRow()
        if fila_sel < 0:
            QMessageBox.warning(self, "Advertencia", "Seleccione una colacion de la tabla")
            return
            
        codigo_c = int(self.tabla_colaciones.item(fila_sel, 0).text())
        estado_actual = self.tabla_colaciones.item(fila_sel, 3).text()
        
        db = SessionLocal()
        try:
            nuevo_estado = 0 if estado_actual == "ACTIVO" else 1
            ColacionRepository.cambiar_estado(db, codigo_c, nuevo_estado)
            QMessageBox.information(self, "Exito", "Estado de la colacion actualizado")
            self.cargar_colaciones()
        except Exception as e:
            QMessageBox.critical(self, "Error", f"No se pudo cambiar el estado: {e}")
        finally:
            db.close()
 
    # =========================================================================
    # TAB: INFORMES SAP (REPORT CONSOLIDADO)
    # =========================================================================
    def setup_tab_reportes(self):
        """
        Configura la pestaña de generación de informes de imputación contable.
        
        Permite filtrar por rango de fechas exactas y por tipo de servicio.
        Muestra la totalización de vales y montos acumulados por cada Centro de Costo,
        así como su respectiva cuenta del libro mayor de SAP.
        """
        layout = QVBoxLayout(self.tab_reportes)
        layout.setContentsMargins(15, 15, 15, 15)
        layout.setSpacing(12)
        
        # Panel superior de Filtros
        filtros_frame = QFrame()
        filtros_frame.setObjectName("filtros_frame")
        filtros_frame.setFrameShape(QFrame.Shape.StyledPanel)
        filtros_frame.setStyleSheet("QFrame#filtros_frame { background-color: #0f172a; border: 1px solid #334155; border-radius: 8px; }")
        
        layout_filtros = QHBoxLayout(filtros_frame)
        layout_filtros.setContentsMargins(15, 15, 15, 15)
        layout_filtros.setSpacing(15)
        
        # Filtro: Fecha Inicio
        v_inicio = QVBoxLayout()
        label_inicio = QLabel("Fecha de Inicio:")
        label_inicio.setFont(QFont("Arial", 10, QFont.Weight.Bold))
        self.fecha_inicio = QDateEdit()
        self.fecha_inicio.setCalendarPopup(True)
        self.fecha_inicio.setDisplayFormat("dd-MM-yyyy")
        hoy = date.today()
        # Inicializa por omisión el primer día del mes actual para conveniencia de cierres mensuales
        self.fecha_inicio.setDate(QDate(hoy.year, hoy.month, 1))
        v_inicio.addWidget(label_inicio)
        v_inicio.addWidget(self.fecha_inicio)
        
        # Filtro: Fecha Fin
        v_fin = QVBoxLayout()
        label_fin = QLabel("Fecha de Fin:")
        label_fin.setFont(QFont("Arial", 10, QFont.Weight.Bold))
        self.fecha_fin = QDateEdit()
        self.fecha_fin.setCalendarPopup(True)
        self.fecha_fin.setDisplayFormat("dd-MM-yyyy")
        self.fecha_fin.setDate(QDate.currentDate())
        v_fin.addWidget(label_fin)
        v_fin.addWidget(self.fecha_fin)
        
        # Filtro: Tipo de Colación (Servicio)
        v_col = QVBoxLayout()
        label_col = QLabel("Servicio / Colacion:")
        label_col.setFont(QFont("Arial", 10, QFont.Weight.Bold))
        self.combo_colacion_reporte = QComboBox()
        self.combo_colacion_reporte.addItem("TODOS", None)
        v_col.addWidget(label_col)
        v_col.addWidget(self.combo_colacion_reporte)
        
        # Botón de Procesamiento de Reportes
        self.btn_generar_reporte = QPushButton("📊 Generar Reporte SAP")
        self.btn_generar_reporte.setMinimumHeight(40)
        self.btn_generar_reporte.clicked.connect(self.generar_reporte_sap)
        
        layout_filtros.addLayout(v_inicio)
        layout_filtros.addLayout(v_fin)
        layout_filtros.addLayout(v_col)
        layout_filtros.addStretch()
        layout_filtros.addWidget(self.btn_generar_reporte)
        
        layout.addWidget(filtros_frame)
        
        # Tabla de Resultados del Reporte SAP
        self.tabla_reporte = QTableWidget()
        self.tabla_reporte.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.tabla_reporte.setColumnCount(7)
        self.tabla_reporte.setHorizontalHeaderLabels([
            "Centro de Costo (Nombre)", "SAP Detalle", "SAP Cuenta Contable", "SAP Centro de Costo", "SAP CEBE (Beneficio)", "Cantidad Vales", "Costo Total Imputación"
        ])
        self.tabla_reporte.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.tabla_reporte.verticalHeader().setDefaultSectionSize(40)
        self.tabla_reporte.verticalHeader().setVisible(False)
        self.tabla_reporte.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        layout.addWidget(self.tabla_reporte)
        
        # Panel inferior de Resumen y Exportación de Planillas
        barra_inferior = QHBoxLayout()
        
        self.label_total_vales = QLabel("Total Vales: 0")
        self.label_total_vales.setFont(QFont("Arial", 14, QFont.Weight.Bold))
        self.label_total_vales.setStyleSheet("color: #cbd5e1;")
        
        self.label_total_monto = QLabel("Total Imputado: $0")
        self.label_total_monto.setFont(QFont("Arial", 14, QFont.Weight.Bold))
        self.label_total_monto.setStyleSheet("color: #38bdf8; margin-left: 25px;")
        
        self.btn_exportar_excel = QPushButton("📥 Exportar Planilla SAP (Excel)")
        self.btn_exportar_excel.setObjectName("btn_success")
        self.btn_exportar_excel.setMinimumHeight(45)
        self.btn_exportar_excel.clicked.connect(self.exportar_reporte_excel)
        
        barra_inferior.addWidget(self.label_total_vales)
        barra_inferior.addWidget(self.label_total_monto)
        barra_inferior.addStretch()
        barra_inferior.addWidget(self.btn_exportar_excel)
        
        layout.addLayout(barra_inferior)
        
        # Cargar los filtros del catálogo de colaciones
        self.cargar_colaciones_combo_reporte()
        
    def cargar_colaciones_combo_reporte(self):
        """Carga dinámicamente las colaciones activas en el filtro combobox de reportabilidad."""
        db = SessionLocal()
        try:
            colaciones = ColacionRepository.listar_activas(db)
            for col in colaciones:
                self.combo_colacion_reporte.addItem(col.descripcion, col.codigo_c)
        except Exception as e:
            logger.error(f"Error cargando combo reportes: {e}")
        finally:
            db.close()
 
    def generar_reporte_sap(self):
        """
        Ejecuta la agregación contable cruzando las tablas de la base de datos relacional.
        
        Lógica:
            Convierte las fechas visuales de QDate a datetime nativo de Python para el motor SQL.
            Llama a 'ValeRepository.obtener_reporte_sap' y renderiza los resultados.
            Calcula aritméticamente los acumulados globales de vales y montos para mostrarlos
            en el panel de resumen.
        """
        q_fecha_in = self.fecha_inicio.date().toPyDate()
        q_fecha_fin = self.fecha_fin.date().toPyDate()
        codigo_c = self.combo_colacion_reporte.currentData()
        
        dt_in = datetime.combine(q_fecha_in, datetime.min.time())
        dt_fin = datetime.combine(q_fecha_fin, datetime.max.time())
        
        db = SessionLocal()
        try:
            resultados = ValeRepository.obtener_reporte_sap(db, dt_in, dt_fin, codigo_c)
            self.tabla_reporte.setRowCount(len(resultados))
            
            total_vales = 0
            total_monto = 0
            
            for index, row in enumerate(resultados):
                item_nombre = QTableWidgetItem(row.nombre_area or "")
                item_detalle = QTableWidgetItem(row.detalle)
                item_cuenta = QTableWidgetItem(str(row.cuenta))
                item_centro = QTableWidgetItem(row.centro)
                item_cebe = QTableWidgetItem(row.cebe)
                
                item_cant = QTableWidgetItem(str(row.cantidad_vales))
                item_cant.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                
                item_costo = QTableWidgetItem(f"${row.costo_total:,}")
                item_costo.setTextAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
                
                total_vales += row.cantidad_vales
                total_monto += row.costo_total
                
                self.tabla_reporte.setItem(index, 0, item_nombre)
                self.tabla_reporte.setItem(index, 1, item_detalle)
                self.tabla_reporte.setItem(index, 2, item_cuenta)
                self.tabla_reporte.setItem(index, 3, item_centro)
                self.tabla_reporte.setItem(index, 4, item_cebe)
                self.tabla_reporte.setItem(index, 5, item_cant)
                self.tabla_reporte.setItem(index, 6, item_costo)
                
            self.label_total_vales.setText(f"Total Vales: {total_vales:,}")
            self.label_total_monto.setText(f"Total Imputado: ${total_monto:,}")
            
        except Exception as e:
            logger.error(f"Error generando reporte SAP: {e}", exc_info=True)
            QMessageBox.critical(self, "Error", f"No se pudo generar el reporte SAP: {e}")
        finally:
            db.close()
 
    def exportar_reporte_excel(self):
        """
        Exporta los datos procesados en la tabla directamente a una planilla Excel (.xlsx)
        replicando el formato de reporte SAP requerido por el cliente (CLV.MOV, Título, Fechas, Totales).
        """
        if self.tabla_reporte.rowCount() == 0:
            QMessageBox.warning(self, "Advertencia", "Genere un reporte primero antes de exportar")
            return
            
        q_fecha_in_str = self.fecha_inicio.date().toPyDate().strftime('%d-%m-%Y')
        q_fecha_fin_str = self.fecha_fin.date().toPyDate().strftime('%d-%m-%Y')
        tipo_colacion = self.combo_colacion_reporte.currentText().upper()
        
        ruta_archivo, _ = QFileDialog.getSaveFileName(
            self, 
            "Guardar Reporte SAP", 
            f"Reporte_SAP_Casino_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx", 
            "Archivos Excel (*.xlsx)"
        )
        
        if not ruta_archivo:
            return
            
        try:
            import openpyxl
            from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
            from openpyxl.utils import get_column_letter
            
            # Crear Libro y Hoja
            wb = openpyxl.Workbook()
            ws = wb.active
            ws.title = "Reporte SAP"
            
            # Ocultar las líneas de cuadrícula para que todo el fondo salga blanco
            ws.views.sheetView[0].showGridLines = False
            
            # 1. Fila 1: Título de la Colación (Centrado y Negrita)
            ws.merge_cells('A1:G1')
            ws['A1'] = tipo_colacion
            ws['A1'].font = Font(name='Tahoma', size=14, bold=True, color='000000')
            ws['A1'].alignment = Alignment(horizontal='center', vertical='center')
            ws.row_dimensions[1].height = 40
            
            # 2. Fila 2: Fechas Desde y Hasta (Desde en A2, Hasta en G2)
            ws['A2'] = f"Desde: {q_fecha_in_str}"
            ws['A2'].font = Font(name='Tahoma', size=10, bold=True)
            ws['A2'].alignment = Alignment(horizontal='left', vertical='center')
            
            ws['G2'] = f"Hasta: {q_fecha_fin_str}"
            ws['G2'].font = Font(name='Tahoma', size=10, bold=True)
            ws['G2'].alignment = Alignment(horizontal='right', vertical='center')
            ws.row_dimensions[2].height = 25
            
            # Fila 3: Espacio en blanco
            ws.row_dimensions[3].height = 10
            
            # 3. Fila 4: Cabecera de la Tabla
            cabeceras = ["CLV.MOV", "C. de costo", "Nº colaciones", "Total $", "cuenta", "centro", "cebe"]
            for col_idx, cab in enumerate(cabeceras, 1):
                cell = ws.cell(row=4, column=col_idx)
                cell.value = cab
                cell.font = Font(name='Tahoma', size=10, bold=True, color='FFFFFF')
                cell.fill = PatternFill(start_color='365F91', end_color='365F91', fill_type='solid') # Azul corporativo elegante
                cell.alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
            ws.row_dimensions[4].height = 28
            
            # Estilos de borde y alineación de datos
            thin_border = Border(
                left=Side(style='thin', color='D9D9D9'),
                right=Side(style='thin', color='D9D9D9'),
                top=Side(style='thin', color='D9D9D9'),
                bottom=Side(style='thin', color='D9D9D9')
            )
            
            total_vales = 0
            total_monto = 0
            
            # 4. Filas 5 en adelante: Renderizado de datos de áreas
            row_idx = 5
            for i in range(self.tabla_reporte.rowCount()):
                vales = int(self.tabla_reporte.item(i, 5).text())
                monto = int(self.tabla_reporte.item(i, 6).text().replace("$", "").replace(".", "").replace(",", ""))
                
                total_vales += vales
                total_monto += monto
                
                # Valores de fila
                ws.cell(row=row_idx, column=1, value=40)  # CLV.MOV (Siempre 40)
                ws.cell(row=row_idx, column=2, value=self.tabla_reporte.item(i, 0).text())  # C. de costo (Nombre)
                ws.cell(row=row_idx, column=3, value=vales)  # Nº colaciones
                ws.cell(row=row_idx, column=4, value=monto)  # Total $
                ws.cell(row=row_idx, column=5, value=int(self.tabla_reporte.item(i, 2).text()))  # cuenta
                ws.cell(row=row_idx, column=6, value=self.tabla_reporte.item(i, 3).text())  # centro
                ws.cell(row=row_idx, column=7, value=self.tabla_reporte.item(i, 4).text())  # cebe
                
                # Formato y bordes de celdas
                for col_idx in range(1, 8):
                    cell = ws.cell(row=row_idx, column=col_idx)
                    cell.border = thin_border
                    cell.font = Font(name='Tahoma', size=10)
                    
                    # Alineaciones específicas
                    if col_idx == 1: # CLV.MOV
                        cell.alignment = Alignment(horizontal='center', vertical='center')
                    elif col_idx == 2: # C. de costo
                        cell.alignment = Alignment(horizontal='left', vertical='center')
                    elif col_idx == 3: # Nº colaciones
                        cell.alignment = Alignment(horizontal='right', vertical='center')
                        cell.number_format = '#,##0'
                    elif col_idx == 4: # Total $
                        cell.alignment = Alignment(horizontal='right', vertical='center')
                        cell.number_format = '$#,##0'
                    else: # cuenta, centro, cebe
                        cell.alignment = Alignment(horizontal='center', vertical='center')
                
                ws.row_dimensions[row_idx].height = 22
                row_idx += 1
                
            # 5. Fila de Totalizador Final
            ws.cell(row=row_idx, column=2, value="Total")  # Etiqueta Total
            ws.cell(row=row_idx, column=3, value=total_vales)  # Sumatoria Vales
            ws.cell(row=row_idx, column=4, value=total_monto)  # Sumatoria Montos
            
            # Estilo contable de Total
            accounting_border = Border(
                top=Side(style='thin', color='000000'),
                bottom=Side(style='double', color='000000')
            )
            
            for col_idx in range(1, 8):
                cell = ws.cell(row=row_idx, column=col_idx)
                cell.font = Font(name='Tahoma', size=10, bold=True)
                cell.border = accounting_border
                
                if col_idx == 2:
                    cell.alignment = Alignment(horizontal='left', vertical='center')
                elif col_idx == 3:
                    cell.alignment = Alignment(horizontal='right', vertical='center')
                    cell.number_format = '#,##0'
                elif col_idx == 4:
                    cell.alignment = Alignment(horizontal='right', vertical='center')
                    cell.number_format = '$#,##0'
            
            ws.row_dimensions[row_idx].height = 25
            
            # 6. Auto-ajuste inteligente de columnas
            for col in ws.columns:
                max_len = 0
                col_letter = get_column_letter(col[0].column)
                # Saltar la primera fila (título fusionado) al calcular anchos
                for cell in col:
                    if cell.row == 1:
                        continue
                    val_str = str(cell.value or '')
                    # Ajuste visual si tiene formato de moneda
                    if cell.column == 4 and isinstance(cell.value, (int, float)):
                        val_str = f"${cell.value:,.0f}"
                    if len(val_str) > max_len:
                        max_len = len(val_str)
                
                ws.column_dimensions[col_letter].width = max(max_len + 5, 12)
                
            # Guardar el Libro
            wb.save(ruta_archivo)
            
            QMessageBox.information(
                self, 
                "Éxito", 
                "El informe contable SAP formateado ha sido exportado exitosamente.\n\n"
                f"Ubicación: {ruta_archivo}"
            )
            
        except Exception as e:
            logger.error(f"Error al guardar reporte formateado SAP: {e}", exc_info=True)
            QMessageBox.critical(self, "Error", f"No se pudo guardar el archivo Excel: {e}")
 
 
# =========================================================================
# DIÁLOGOS DE CREACIÓN / EDICIÓN (SUB-DIALOGOS CRUD INTERACTIVOS)
# =========================================================================
 
# 1. DIALOGO TRABAJADOR
class TrabajadorDialog(QDialog):
    """
    Subdiálogo para crear y modificar trabajadores.
    
    Implementa controles estrictos de validación del RUT Chileno (DV y longitud)
    y asocia al empleado a su imputación contable correspondiente.
    """
    def __init__(self, parent=None, trabajador_rut=None):
        """
        Configura el formulario.
        Si se le provee un 'trabajador_rut', actúa en modo Edición (bloqueando el RUT).
        """
        super().__init__(parent)
        self.trabajador_rut = trabajador_rut
        self.setWindowTitle("Nuevo Trabajador" if not trabajador_rut else "Editar Trabajador")
        self.setMinimumSize(450, 350)
        self.setModal(True)
        
        self.initUI()
        if trabajador_rut:
            self.cargar_datos()
            
    def initUI(self):
        """Crea el formulario y pobla los combobox con datos de PostgreSQL."""
        layout = QVBoxLayout(self)
        form_layout = QFormLayout()
        
        # Inputs de datos
        self.input_rut = QLineEdit()
        self.input_rut.setPlaceholderText("RUT: 12.345.678-9")
        if self.trabajador_rut:
            self.input_rut.setEnabled(False) # Impedir alteración de clave primaria en base de datos
            
        self.input_nombres = QLineEdit()
        self.input_nombres.setPlaceholderText("Nombres del trabajador")
        
        self.input_ap_p = QLineEdit()
        self.input_ap_p.setPlaceholderText("Apellido Paterno")
        
        self.input_ap_m = QLineEdit()
        self.input_ap_m.setPlaceholderText("Apellido Materno")
        
        self.combo_area = QComboBox()
        self.combo_area.setMinimumHeight(35)
        
        # Consulta de áreas activas para imputar contablemente al trabajador
        db = SessionLocal()
        try:
            areas = AreaRepository.listar_activas(db)
            for a in areas:
                self.combo_area.addItem(f"{a.nombre} (SAP: {a.centro})", a.codigo_a)
        except Exception as e:
            logger.error(f"Error cargando areas en dialogo: {e}")
        finally:
            db.close()
            
        self.combo_estado = QComboBox()
        self.combo_estado.addItem("Activo", 1)
        self.combo_estado.addItem("Inactivo", 0)
        
        # Disposición del Formulario
        form_layout.addRow("R.U.T (*):", self.input_rut)
        form_layout.addRow("Nombres (*):", self.input_nombres)
        form_layout.addRow("Apellido Paterno (*):", self.input_ap_p)
        form_layout.addRow("Apellido Materno (*):", self.input_ap_m)
        form_layout.addRow("Centro de Costo SAP (*):", self.combo_area)
        form_layout.addRow("Estado (*):", self.combo_estado)
        
        layout.addLayout(form_layout)
        
        # Botonera Aceptar/Cancelar
        botones = QHBoxLayout()
        btn_guardar = QPushButton("Guardar")
        btn_guardar.setObjectName("btn_success")
        btn_guardar.clicked.connect(self.guardar_datos)
        
        btn_cancelar = QPushButton("Cancelar")
        btn_cancelar.setObjectName("btn_danger")
        btn_cancelar.clicked.connect(self.reject)
        
        botones.addWidget(btn_guardar)
        botones.addWidget(btn_cancelar)
        layout.addLayout(botones)
 
    def cargar_datos(self):
        """Carga los datos actuales del trabajador seleccionado en el formulario de edición."""
        db = SessionLocal()
        try:
            trabajador = TrabajadorRepository.obtener_por_rut(db, self.trabajador_rut)
            pertenencia = db.query(Pertenece).filter(Pertenece.rut == self.trabajador_rut).first()
            
            if trabajador:
                self.input_rut.setText(trabajador.rut)
                self.input_nombres.setText(trabajador.nombres)
                self.input_ap_p.setText(trabajador.apellido_p)
                self.input_ap_m.setText(trabajador.apellido_m)
                
                idx_est = self.combo_estado.findData(trabajador.estado)
                self.combo_estado.setCurrentIndex(idx_est)
                
                if pertenencia:
                    idx_area = self.combo_area.findData(pertenencia.codigo_a)
                    self.combo_area.setCurrentIndex(idx_area)
        except Exception as e:
            logger.error(f"Error cargando trabajador en dialogo: {e}")
        finally:
            db.close()
 
    def guardar_datos(self):
        """
        Valida e inserta/actualiza el registro en base de datos.
        
        Reglas de Negocio Aplicadas:
            1. Todos los campos obligatorios (*) deben estar completos.
            2. Se ejecuta verificación algorítmica del RUT chileno mediante 'validar_rut_chileno'.
            3. Se estandariza el formato del RUT con puntos y guion antes de guardar.
        """
        rut = self.input_rut.text().strip()
        nombres = self.input_nombres.text().strip()
        ap_p = self.input_ap_p.text().strip()
        ap_m = self.input_ap_m.text().strip()
        codigo_a = self.combo_area.currentData()
        estado = self.combo_estado.currentData()
        
        if not rut or not nombres or not ap_p or not ap_m or codigo_a is None:
            QMessageBox.warning(self, "Error", "Complete todos los campos obligatorios (*)")
            return
            
        # Validación del dígito verificador del RUT
        if not validar_rut_chileno(rut):
            QMessageBox.critical(self, "Error", "El RUT ingresado no es válido")
            return
            
        rut_formateado = formatear_rut_chileno(rut)
        
        db = SessionLocal()
        try:
            if not self.trabajador_rut:
                # CREACIÓN DE REGISTRO NUEVO
                if TrabajadorRepository.obtener_por_rut(db, rut_formateado):
                    QMessageBox.warning(self, "Error", "El trabajador ya existe en la base de datos")
                    return
                TrabajadorRepository.crear_trabajador(db, rut_formateado, nombres, ap_p, ap_m, codigo_a)
                QMessageBox.information(self, "Exito", "Trabajador creado exitosamente")
            else:
                # EDICIÓN DE REGISTRO EXISTENTE
                TrabajadorRepository.actualizar_trabajador(db, rut_formateado, nombres, ap_p, ap_m, codigo_a, estado)
                QMessageBox.information(self, "Exito", "Trabajador actualizado exitosamente")
            self.accept()
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Error al guardar datos: {e}")
        finally:
            db.close()
 
 
# 2. DIALOGO CENTRO DE COSTO SAP (AREA)
class AreaDialog(QDialog):
    """
    Subdiálogo para crear y modificar centros de costo SAP (Áreas).
    
    Asegura consistencia contable validando que la cuenta del libro mayor de SAP sea
    estrictamente numérica.
    """
    def __init__(self, parent=None, area_codigo=None):
        super().__init__(parent)
        self.area_codigo = area_codigo
        self.setWindowTitle("Nuevo Centro de Costo SAP" if not area_codigo else "Editar Centro de Costo SAP")
        self.setMinimumSize(450, 380)
        self.setModal(True)
        
        self.initUI()
        if area_codigo:
            self.cargar_datos()
            
    def initUI(self):
        """Genera el formulario para entrada de códigos contables SAP."""
        layout = QVBoxLayout(self)
        form_layout = QFormLayout()
        
        self.input_nombre = QLineEdit()
        self.input_nombre.setPlaceholderText("Ej: PLANTA PROCESO (para SAP)")
        
        self.input_detalle = QLineEdit()
        self.input_detalle.setPlaceholderText("Descripción larga del centro de costo")
        
        self.input_cuenta = QLineEdit()
        self.input_cuenta.setPlaceholderText("Ej: 512010 (Solo números SAP)")
        
        self.input_centro = QLineEdit()
        self.input_centro.setPlaceholderText("Ej: CS001")
        
        self.input_cebe = QLineEdit()
        self.input_cebe.setPlaceholderText("Ej: CE001 (Centro de Beneficios SAP)")
        
        self.combo_estado = QComboBox()
        self.combo_estado.addItem("Activo", 1)
        self.combo_estado.addItem("Inactivo", 0)
        
        form_layout.addRow("Nombre SAP (*):", self.input_nombre)
        form_layout.addRow("Detalle / Nombre (*):", self.input_detalle)
        form_layout.addRow("Cuenta Contable SAP (*):", self.input_cuenta)
        form_layout.addRow("Centro de Costo SAP (*):", self.input_centro)
        form_layout.addRow("CEBE SAP (*):", self.input_cebe)
        form_layout.addRow("Estado (*):", self.combo_estado)
        
        layout.addLayout(form_layout)
        
        botones = QHBoxLayout()
        btn_guardar = QPushButton("Guardar")
        btn_guardar.setObjectName("btn_success")
        btn_guardar.clicked.connect(self.guardar_datos)
        
        btn_cancelar = QPushButton("Cancelar")
        btn_cancelar.setObjectName("btn_danger")
        btn_cancelar.clicked.connect(self.reject)
        
        botones.addWidget(btn_guardar)
        botones.addWidget(btn_cancelar)
        layout.addLayout(botones)
 
    def cargar_datos(self):
        """Pobla los campos con los valores del área contable SAP."""
        db = SessionLocal()
        try:
            area = AreaRepository.obtener_por_codigo(db, self.area_codigo)
            if area:
                self.input_nombre.setText(area.nombre or "")
                self.input_detalle.setText(area.detalle)
                self.input_cuenta.setText(str(area.cuenta))
                self.input_centro.setText(area.centro)
                self.input_cebe.setText(area.cebe)
                
                idx_est = self.combo_estado.findData(area.estado)
                self.combo_estado.setCurrentIndex(idx_est)
        except Exception as e:
            logger.error(f"Error cargando area contable: {e}")
        finally:
            db.close()
 
    def guardar_datos(self):
        """Valida que los campos contables cumplan con la tipificación requerida por SAP."""
        nombre = self.input_nombre.text().strip().upper()
        detalle = self.input_detalle.text().strip()
        cuenta_str = self.input_cuenta.text().strip()
        centro = self.input_centro.text().strip().upper()
        cebe = self.input_cebe.text().strip().upper()
        estado = self.combo_estado.currentData()
        
        if not nombre or not detalle or not cuenta_str or not centro or not cebe:
            QMessageBox.warning(self, "Error", "Complete todos los campos obligatorios (*)")
            return
            
        try:
            # La cuenta del libro mayor de SAP debe ser enteramente numérica
            cuenta = int(cuenta_str)
        except ValueError:
            QMessageBox.critical(self, "Error", "La Cuenta Contable SAP debe ser exclusivamente numérica")
            return
            
        db = SessionLocal()
        try:
            if not self.area_codigo:
                AreaRepository.crear_area(db, detalle, cuenta, centro, cebe, nombre)
                QMessageBox.information(self, "Exito", "Centro de Costo SAP creado exitosamente")
            else:
                AreaRepository.actualizar_area(db, self.area_codigo, detalle, cuenta, centro, cebe, nombre, estado)
                QMessageBox.information(self, "Exito", "Centro de Costo SAP actualizado exitosamente")
            self.accept()
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Error al guardar: {e}")
        finally:
            db.close()
 
 
# 3. DIALOGO COLACION
class ColacionDialog(QDialog):
    """
    Subdiálogo para crear y modificar colaciones.
    
    Valida que el valor monetario del plato sea exclusivamente numérico y entero.
    """
    def __init__(self, parent=None, colacion_codigo=None):
        super().__init__(parent)
        self.colacion_codigo = colacion_codigo
        self.setWindowTitle("Nueva Colacion" if not colacion_codigo else "Editar Colacion")
        self.setMinimumSize(400, 250)
        self.setModal(True)
        
        self.initUI()
        if colacion_codigo:
            self.cargar_datos()
            
    def initUI(self):
        """Genera el formulario para el catálogo de menús."""
        layout = QVBoxLayout(self)
        form_layout = QFormLayout()
        
        self.input_descripcion = QLineEdit()
        self.input_descripcion.setPlaceholderText("Ej: DESAYUNO / ALMUERZO O CENA / COLACIÓN")
        
        self.input_monto = QLineEdit()
        self.input_monto.setPlaceholderText("Monto o valor del servicio en pesos")
        
        self.combo_estado = QComboBox()
        self.combo_estado.addItem("Activo", 1)
        self.combo_estado.addItem("Inactivo", 0)
        
        form_layout.addRow("Descripción Colación (*):", self.input_descripcion)
        form_layout.addRow("Valor / Costo ($) (*):", self.input_monto)
        form_layout.addRow("Estado (*):", self.combo_estado)
        
        layout.addLayout(form_layout)
        
        botones = QHBoxLayout()
        btn_guardar = QPushButton("Guardar")
        btn_guardar.setObjectName("btn_success")
        btn_guardar.clicked.connect(self.guardar_datos)
        
        btn_cancelar = QPushButton("Cancelar")
        btn_cancelar.setObjectName("btn_danger")
        btn_cancelar.clicked.connect(self.reject)
        
        botones.addWidget(btn_guardar)
        botones.addWidget(btn_cancelar)
        layout.addLayout(botones)
 
    def cargar_datos(self):
        """Pobla los campos con la descripción y precio del menú."""
        db = SessionLocal()
        try:
            col = ColacionRepository.obtener_por_codigo(db, self.colacion_codigo)
            if col:
                self.input_descripcion.setText(col.descripcion)
                self.input_monto.setText(str(col.monto))
                
                idx_est = self.combo_estado.findData(col.estado)
                self.combo_estado.setCurrentIndex(idx_est)
        except Exception as e:
            logger.error(f"Error cargando colacion: {e}")
        finally:
            db.close()
 
    def guardar_datos(self):
        """Aplica validaciones al precio del plato y lo guarda en base de datos."""
        descripcion = self.input_descripcion.text().strip().upper()
        monto_str = self.input_monto.text().strip()
        estado = self.combo_estado.currentData()
        
        if not descripcion or not monto_str:
            QMessageBox.warning(self, "Error", "Complete todos los campos obligatorios (*)")
            return
            
        try:
            monto = int(monto_str)
        except ValueError:
            QMessageBox.critical(self, "Error", "El valor o costo de la colación debe ser numérico")
            return
            
        db = SessionLocal()
        try:
            if not self.colacion_codigo:
                # Evitar registros duplicados con la misma glosa de menú
                if ColacionRepository.obtener_por_descripcion(db, descripcion):
                    QMessageBox.warning(self, "Error", f"El servicio '{descripcion}' ya existe en la BD")
                    return
                ColacionRepository.crear_colacion(db, descripcion, monto)
                QMessageBox.information(self, "Exito", "Colación creada correctamente")
            else:
                ColacionRepository.actualizar_colacion(db, self.colacion_codigo, descripcion, monto, estado)
                QMessageBox.information(self, "Exito", "Colación actualizada correctamente")
            self.accept()
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Error al guardar: {e}")
        finally:
            db.close()
 
 
if __name__ == "__main__":
    from PyQt6.QtWidgets import QApplication
    app = QApplication(sys.argv)
    window = AdminMainWindow()
    window.show()
    sys.exit(app.exec())
