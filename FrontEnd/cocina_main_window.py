# -*- coding: utf-8 -*-
"""
Ventana Principal de Cocina (Módulo de Consulta para Cocineras).

Permite al personal de cocina monitorear en tiempo real qué trabajadores
tienen permitido retirar colaciones y si ya emitieron su vale del día actual.
"""
import sys
import os
from datetime import datetime, time

from PyQt6.QtWidgets import (QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, 
                             QTableWidget, QTableWidgetItem, QLabel, 
                             QPushButton, QLineEdit, QHeaderView, QFrame,
                             QMessageBox, QComboBox, QAbstractItemView)
from PyQt6.QtCore import Qt, QTimer
from PyQt6.QtGui import QFont, QIcon, QColor, QBrush

# Configurar ruta raíz para importación local
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from config.database import SessionLocal
from models.trabajador import Trabajador
from models.area import Area
from models.pertenece import Pertenece
from models.tiene import Tiene
from utils import get_logger
from config import settings

logger = get_logger(__name__)

# --- HOJA DE ESTILOS PREMIUM PARA COCINA ---
# Diseñada en tonos oscuros elegantes con acentos de color verde esmeralda y rojo coral
# para destacar legibilidad en pantallas de cocina.
ESTILO_COCINA = """
    QMainWindow {
        background-color: #0f172a; /* Twilight Dark slate blue */
    }
    
    QLabel {
        color: #cbd5e1;
        font-family: 'Segoe UI', Arial, sans-serif;
        border: none;
        background-color: transparent;
    }
    
    /* Contenedor Principal */
    QWidget#contenedor_principal {
        background-color: #1e293b;
        border: 1px solid #334155;
        border-radius: 12px;
    }
    
    /* Tablas en Dark Mode */
    QTableWidget {
        border: 1px solid #334155;
        background-color: #0f172a;
        gridline-color: #1e293b;
        font-family: 'Segoe UI', Arial, sans-serif;
        font-size: 14px;
        color: #cbd5e1;
        selection-background-color: #0284c7;
        selection-color: #ffffff;
        border-radius: 6px;
    }
    
    QTableWidget::item {
        padding: 10px;
    }
    
    QTableWidget::item:hover {
        background-color: #1e293b;
    }
    
    QHeaderView::section {
        background-color: #1e293b;
        color: #94a3b8;
        padding: 12px;
        font-weight: bold;
        font-size: 13px;
        border: none;
        border-bottom: 2px solid #334155;
        border-right: 1px solid #334155;
    }
    
    /* Botón */
    QPushButton {
        background-color: #0284c7;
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
    
    /* Input Búsqueda */
    QLineEdit {
        border: 1px solid #475569;
        border-radius: 6px;
        padding: 12px;
        font-size: 14px;
        background-color: #0f172a;
        color: #f8fafc;
    }
    
    QLineEdit:focus {
        border-color: #38bdf8;
        background-color: #1e293b;
    }

    /* Selector QComboBox */
    QComboBox {
        border: 1px solid #475569;
        border-radius: 6px;
        padding: 10px 14px;
        font-size: 14px;
        background-color: #0f172a;
        color: #f8fafc;
        min-width: 200px;
    }
    QComboBox::drop-down {
        border: 0px;
    }
    QComboBox QAbstractItemView {
        background-color: #0f172a;
        color: #cbd5e1;
        selection-background-color: #0284c7;
        selection-color: #ffffff;
        outline: 0px;
    }
"""

class CocinaMainWindow(QMainWindow):
    """
    Ventana principal del Módulo de Cocina.
    """
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Casino Salmones Antártica - Módulo de Cocina")
        self.setStyleSheet(ESTILO_COCINA)
        self.setMinimumSize(1000, 700)
        
        # --- CARGAR EL ICONO DE LA VENTANA ---
        if getattr(sys, 'frozen', False) and hasattr(sys, '_MEIPASS'):
            ruta_base = sys._MEIPASS
        else:
            ruta_base = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
            
        ruta_icon = os.path.join(ruta_base, "images", settings.ICON_FILENAME)
        if os.path.exists(ruta_icon):
            self.setWindowIcon(QIcon(ruta_icon))
        
        self.todos_los_datos = []  # Almacén de filas para filtrado en memoria
        self.initUI()
        self.cargar_datos_trabajadores()
        
    def initUI(self):
        # Widget y layout central
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        layout_principal = QVBoxLayout(central_widget)
        layout_principal.setContentsMargins(20, 20, 20, 20)
        layout_principal.setSpacing(15)
        
        # --- HEADER BANNER ---
        header_frame = QFrame()
        header_frame.setFixedHeight(80)
        header_frame.setStyleSheet("background-color: #1e293b; border-bottom: 2px solid #334155; border-radius: 8px;")
        layout_header = QHBoxLayout(header_frame)
        layout_header.setContentsMargins(20, 10, 20, 10)
        
        lbl_titulo = QLabel("MONITOR DE VALES DE CASINO - COCINA")
        lbl_titulo.setFont(QFont("Segoe UI", 18, QFont.Weight.Bold))
        lbl_titulo.setStyleSheet("color: #ffffff;")
        
        lbl_tipo = QLabel("Vista de Cocineras")
        lbl_tipo.setFont(QFont("Segoe UI", 10, QFont.Weight.Bold))
        lbl_tipo.setStyleSheet("color: #10b981; background-color: #064e3b; padding: 6px 12px; border-radius: 4px;")
        
        layout_header.addWidget(lbl_titulo)
        layout_header.addStretch()
        layout_header.addWidget(lbl_tipo)
        
        layout_principal.addWidget(header_frame)
        
        # --- CONTENEDOR PRINCIPAL ---
        contenedor = QWidget()
        contenedor.setObjectName("contenedor_principal")
        layout_contenedor = QVBoxLayout(contenedor)
        layout_contenedor.setContentsMargins(20, 20, 20, 20)
        layout_contenedor.setSpacing(15)
        
        # Barra de controles superiores (Buscador, Filtro y Refresh)
        barra_controles = QHBoxLayout()
        barra_controles.setSpacing(15)
        
        # Buscador interactivo
        self.input_buscar = QLineEdit()
        self.input_buscar.setPlaceholderText("Buscar por RUT, Nombre o Apellido...")
        self.input_buscar.setMinimumWidth(350)
        self.input_buscar.textChanged.connect(self.filtrar_tabla)
        
        # Filtro de vale
        lbl_filtro = QLabel("Filtro Vale:")
        lbl_filtro.setFont(QFont("Segoe UI", 10, QFont.Weight.Bold))
        
        self.combo_filtro_vale = QComboBox()
        self.combo_filtro_vale.addItems([
            "Mostrar Todos",
            "Solo Canjeados (Sí)",
            "Solo Pendientes (No)"
        ])
        self.combo_filtro_vale.currentIndexChanged.connect(self.filtrar_tabla)
        
        # Botón de refresco manual
        self.btn_refrescar = QPushButton("🔄 Actualizar Datos")
        self.btn_refrescar.setMinimumHeight(45)
        self.btn_refrescar.clicked.connect(self.cargar_datos_trabajadores)
        
        barra_controles.addWidget(self.input_buscar)
        barra_controles.addWidget(lbl_filtro)
        barra_controles.addWidget(self.combo_filtro_vale)
        barra_controles.addStretch()
        barra_controles.addWidget(self.btn_refrescar)
        
        layout_contenedor.addLayout(barra_controles)
        
        # Tabla de Trabajadores
        self.tabla_trabajadores = QTableWidget()
        self.tabla_trabajadores.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.tabla_trabajadores.setColumnCount(4)
        self.tabla_trabajadores.setHorizontalHeaderLabels([
            "R.U.T", "Nombre Trabajador", "Área / Centro de Costo", "¿RETIRÓ VALE HOY?"
        ])
        self.tabla_trabajadores.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.tabla_trabajadores.verticalHeader().setDefaultSectionSize(45)
        self.tabla_trabajadores.verticalHeader().setVisible(False)
        self.tabla_trabajadores.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        layout_contenedor.addWidget(self.tabla_trabajadores)
        
        # Barra inferior de estado rápido
        self.lbl_estado = QLabel("Cargando información...")
        self.lbl_estado.setFont(QFont("Arial", 11, QFont.Weight.Bold))
        self.lbl_estado.setStyleSheet("color: #94a3b8;")
        layout_contenedor.addWidget(self.lbl_estado)
        
        layout_principal.addWidget(contenedor)
        
    def cargar_datos_trabajadores(self):
        """Carga todos los trabajadores de la base de datos junto con su estado de vale diario."""
        self.lbl_estado.setText("Actualizando datos desde el servidor...")
        self.btn_refrescar.setEnabled(False)
        
        db = SessionLocal()
        try:
            # 1. Obtener todos los trabajadores activos con sus áreas
            resultados = db.query(Trabajador, Area).\
                outerjoin(Pertenece, Trabajador.rut == Pertenece.rut).\
                outerjoin(Area, Pertenece.codigo_a == Area.codigo_a).\
                filter(Trabajador.estado == 1).\
                order_by(Trabajador.nombres).all()
            
            # 2. Obtener los vales emitidos hoy para marcarlos de forma consolidada en memoria
            hoy_inicio = datetime.combine(datetime.now().date(), time.min)
            hoy_fin = datetime.combine(datetime.now().date(), time.max)
            vales_hoy = db.query(Tiene.rut).filter(
                Tiene.fecha >= hoy_inicio,
                Tiene.fecha <= hoy_fin
            ).all()
            
            # Formatear ruts de hoy a un conjunto limpio para comprobación O(1) ultra rápida
            ruts_con_vale = {v[0].replace(".", "").replace("-", "").replace(" ", "").upper() for v in vales_hoy if v[0]}
            
            self.todos_los_datos = []
            for t, a in resultados:
                partes_nombre = [t.nombres, t.apellido_p, t.apellido_m]
                nombre_completo = " ".join([p for p in partes_nombre if p]).upper()
                nombre_area = a.nombre if a else "SIN ÁREA ASIGNADA"
                
                # Comprobar si el rut limpio está en el conjunto de hoy
                rut_limpio = t.rut.replace(".", "").replace("-", "").replace(" ", "").upper()
                ya_saco_vale = rut_limpio in ruts_con_vale
                
                self.todos_los_datos.append({
                    "rut": t.rut,
                    "nombre": nombre_completo,
                    "area": nombre_area,
                    "saco_vale": ya_saco_vale
                })
                
            self.filtrar_tabla()
            
            # Calcular resumen rápido de estado
            total_empleados = len(self.todos_los_datos)
            total_vales = sum(1 for x in self.todos_los_datos if x["saco_vale"])
            
            self.lbl_estado.setText(
                f"Total Trabajadores Activos: {total_empleados} | Vales Emitidos Hoy: {total_vales}"
            )
            
        except Exception as e:
            logger.error(f"Error cargando datos en panel de cocina: {e}", exc_info=True)
            QMessageBox.critical(self, "Error de Datos", f"No se pudo consultar el servidor de base de datos:\n\n{e}")
        finally:
            db.close()
            self.btn_refrescar.setEnabled(True)
            
    def filtrar_tabla(self):
        """Filtra y renderiza la información de la tabla según el texto del buscador y el filtro de vales."""
        busqueda = self.input_buscar.text().strip().lower()
        filtro_vale = self.combo_filtro_vale.currentIndex() # 0: Mostrar Todos, 1: Solo Canjeados, 2: Solo Pendientes
        
        # Filtrar la lista completa en memoria
        datos_filtrados = []
        for x in self.todos_los_datos:
            matches_text = (not busqueda or 
                            busqueda in x["rut"].lower() or 
                            busqueda in x["nombre"].lower() or 
                            busqueda in x["area"].lower())
            
            matches_vale = True
            if filtro_vale == 1:
                matches_vale = x["saco_vale"]
            elif filtro_vale == 2:
                matches_vale = not x["saco_vale"]
                
            if matches_text and matches_vale:
                datos_filtrados.append(x)
                
        # Poblar la grilla de la UI
        self.tabla_trabajadores.setRowCount(len(datos_filtrados))
        
        for idx, x in enumerate(datos_filtrados):
            # Cargar celdas de texto
            item_rut = QTableWidgetItem(x["rut"])
            item_nombre = QTableWidgetItem(x["nombre"])
            item_area = QTableWidgetItem(x["area"])
            
            # Celda de estado del Vale (Visualmente Premium: Con color verde o rojo de advertencia)
            item_vale = QTableWidgetItem()
            item_vale.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            
            if x["saco_vale"]:
                item_vale.setText("✔ SÍ, CANJEADO")
                item_vale.setForeground(QColor("#10b981")) # Verde esmeralda brillante
                
                # Resaltar la fila completa para los que ya sacaron el vale (Fondo verde oscuro suave)
                bg_color = QColor("#022c22") # Soft emerald dark green
                item_rut.setBackground(QBrush(bg_color))
                item_nombre.setBackground(QBrush(bg_color))
                item_area.setBackground(QBrush(bg_color))
                item_vale.setBackground(QBrush(bg_color))
                
                # Fuente en negrita y color blanco para el resto del texto
                font = self.tabla_trabajadores.font()
                font.setBold(True)
                item_rut.setFont(font)
                item_nombre.setFont(font)
                item_area.setFont(font)
                item_vale.setFont(font)
                
                item_rut.setForeground(QColor("#ffffff"))
                item_nombre.setForeground(QColor("#ffffff"))
                item_area.setForeground(QColor("#ffffff"))
            else:
                item_vale.setText("✖ NO HA RETIRADO")
                item_vale.setForeground(QColor("#f87171")) # Rojo suave brillante
                font = self.tabla_trabajadores.font()
                font.setBold(True)
                item_vale.setFont(font)
                
            self.tabla_trabajadores.setItem(idx, 0, item_rut)
            self.tabla_trabajadores.setItem(idx, 1, item_nombre)
            self.tabla_trabajadores.setItem(idx, 2, item_area)
            self.tabla_trabajadores.setItem(idx, 3, item_vale)

