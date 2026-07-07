# -*- coding: utf-8 -*-
"""
Ventana Principal de Informes (Módulo de Consultas y Reportes SAP).

Permite visualizar la imputación contable de los consumos del casino en caliente
y exportar los resultados directamente a planillas Excel con el formato corporativo SAP.
"""
import sys
import os
import pandas as pd
from datetime import datetime, date

from PyQt6.QtWidgets import (QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, 
                              QTableWidget, QTableWidgetItem, QLabel, 
                              QPushButton, QComboBox, QDateEdit, 
                              QMessageBox, QFileDialog, QHeaderView, QFrame,
                              QAbstractItemView)
from PyQt6.QtCore import Qt, QDate
from PyQt6.QtGui import QFont, QIcon, QPixmap

# Configurar ruta raíz para importación local
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from config.database import SessionLocal
from database.colacion_repo import ColacionRepository
from database.vale_repo import ValeRepository
from utils import get_logger
from config import settings

logger = get_logger(__name__)

# --- HOJA DE ESTILOS PREMIUM PARA REPORTES ---
ESTILO_REPORTES = """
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
    
    /* Contenedor Principal */
    QWidget#contenedor_principal {
        background-color: #1e293b;
        border: 1px solid #334155;
        border-radius: 12px;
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

class ReportesMainWindow(QMainWindow):
    """
    Ventana principal del Módulo de Informes.
    
    Muestra de forma exclusiva el panel de consultas contables e informes SAP,
    aislando las acciones de reportabilidad de los CRUDs de administración.
    """
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Casino Salmones Antártica - Módulo de Informes SAP")
        self.setStyleSheet(ESTILO_REPORTES)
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
        
        # Logotipo / Título
        lbl_titulo = QLabel("MÓDULO DE REPORTES CONTABLES SAP")
        lbl_titulo.setFont(QFont("Segoe UI", 18, QFont.Weight.Bold))
        lbl_titulo.setStyleSheet("color: #ffffff;")
        
        lbl_tipo = QLabel("Acceso de Consultas")
        lbl_tipo.setFont(QFont("Segoe UI", 10, QFont.Weight.Bold))
        lbl_tipo.setStyleSheet("color: #38bdf8; background-color: #0f172a; padding: 6px 12px; border-radius: 4px;")
        
        layout_header.addWidget(lbl_titulo)
        layout_header.addStretch()
        layout_header.addWidget(lbl_tipo)
        
        layout_principal.addWidget(header_frame)
        
        # --- CONTENEDOR DE REPORTES ---
        self.contenedor_reportes = QWidget()
        self.contenedor_reportes.setObjectName("contenedor_principal")
        layout_reportes = QVBoxLayout(self.contenedor_reportes)
        layout_reportes.setContentsMargins(20, 20, 20, 20)
        layout_reportes.setSpacing(15)
        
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
        
        layout_reportes.addWidget(filtros_frame)
        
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
        layout_reportes.addWidget(self.tabla_reporte)
        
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
        
        layout_reportes.addLayout(barra_inferior)
        
        layout_principal.addWidget(self.contenedor_reportes)
        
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
        """Ejecuta la agregación contable cruzando las tablas de la base de datos relacional."""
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
        """Exporta los datos procesados en la tabla directamente a una planilla Excel con formato SAP premium."""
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
            
            wb = openpyxl.Workbook()
            ws = wb.active
            ws.title = "Reporte SAP"
            
            # Desactivar líneas de cuadrícula por defecto (usaremos bordes personalizados)
            ws.views.sheetView[0].showGridLines = False
            
            # Paleta de colores - "Premium Corporate Slate"
            color_banner_bg = "0F172A"       # Pizarra Oscuro (Deep Slate)
            color_accent_text = "38BDF8"     # Azul Cielo Brillante (Sky Blue)
            color_header_bg = "1E293B"       # Slate Medio
            color_zebra_bg = "F8FAFC"        # Blanco Azulado Suave
            color_total_bg = "F1F5F9"        # Gris Slate Suave
            color_text_dark = "0F172A"       # Texto principal
            color_border_light = "E2E8F0"    # Líneas de cuadrícula suaves
            
            # 1. Fila 1: Banner Principal - Título Corporativo
            ws.merge_cells('A1:G1')
            ws['A1'] = "CASINO SALMONES ANTÁRTICA"
            ws['A1'].font = Font(name='Segoe UI', size=14, bold=True, color='FFFFFF')
            ws['A1'].fill = PatternFill(start_color=color_banner_bg, end_color=color_banner_bg, fill_type='solid')
            ws['A1'].alignment = Alignment(horizontal='center', vertical='center')
            ws.row_dimensions[1].height = 35
            
            # 2. Fila 2: Banner Secundario - Subtítulo
            ws.merge_cells('A2:G2')
            ws['A2'] = f"REPORTE DE IMPUTACIÓN CONTABLE SAP  •  {tipo_colacion}"
            ws['A2'].font = Font(name='Segoe UI', size=10, bold=True, color=color_accent_text)
            ws['A2'].fill = PatternFill(start_color=color_banner_bg, end_color=color_banner_bg, fill_type='solid')
            ws['A2'].alignment = Alignment(horizontal='center', vertical='center')
            ws.row_dimensions[2].height = 25
            
            # 3. Fila 3: Información de Rango y Fecha de Emisión (con espaciador visual)
            ws['A3'] = f"  Período: {q_fecha_in_str} al {q_fecha_fin_str}"
            ws['A3'].font = Font(name='Segoe UI', size=9, bold=True, color='64748B')
            ws['A3'].alignment = Alignment(horizontal='left', vertical='center')
            
            ws.merge_cells('E3:G3')
            ws['E3'] = f"Generado: {datetime.now().strftime('%d-%m-%Y %H:%M:%S')}  "
            ws['E3'].font = Font(name='Segoe UI', size=9, italic=True, color='64748B')
            ws['E3'].alignment = Alignment(horizontal='right', vertical='center')
            ws.row_dimensions[3].height = 28
            
            # Fila vacía de separación
            ws.row_dimensions[4].height = 8
            
            # 4. Fila 5: Cabecera de la Tabla
            cabeceras = ["CLV.MOV", "Centro de Costo", "Nº Colaciones", "Monto Total", "Cuenta Mayor", "Centro SAP", "CEBE SAP"]
            for col_idx, cab in enumerate(cabeceras, 1):
                cell = ws.cell(row=5, column=col_idx)
                cell.value = cab
                cell.font = Font(name='Segoe UI', size=9, bold=True, color='FFFFFF')
                cell.fill = PatternFill(start_color=color_header_bg, end_color=color_header_bg, fill_type='solid')
                cell.alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
                
                # Borde inferior del header
                cell.border = Border(
                    bottom=Side(style='medium', color='0F172A'),
                    left=Side(style='thin', color='475569'),
                    right=Side(style='thin', color='475569')
                )
            ws.row_dimensions[5].height = 28
            
            # Estilos de borde de celdas de datos
            border_data = Border(
                left=Side(style='thin', color=color_border_light),
                right=Side(style='thin', color=color_border_light),
                top=Side(style='thin', color=color_border_light),
                bottom=Side(style='thin', color=color_border_light)
            )
            
            total_vales = 0
            total_monto = 0
            
            row_idx = 6
            for i in range(self.tabla_reporte.rowCount()):
                vales = int(self.tabla_reporte.item(i, 5).text())
                monto = int(self.tabla_reporte.item(i, 6).text().replace("$", "").replace(".", "").replace(",", ""))
                
                total_vales += vales
                total_monto += monto
                
                ws.cell(row=row_idx, column=1, value=40)
                ws.cell(row=row_idx, column=2, value=self.tabla_reporte.item(i, 0).text())
                ws.cell(row=row_idx, column=3, value=vales)
                ws.cell(row=row_idx, column=4, value=monto)
                ws.cell(row=row_idx, column=5, value=int(self.tabla_reporte.item(i, 2).text()))
                ws.cell(row=row_idx, column=6, value=self.tabla_reporte.item(i, 3).text())
                ws.cell(row=row_idx, column=7, value=self.tabla_reporte.item(i, 4).text())
                
                # Cebra: alternar fondo gris suave
                fill_row = PatternFill(start_color=color_zebra_bg, end_color=color_zebra_bg, fill_type='solid') if row_idx % 2 == 1 else PatternFill(fill_type=None)
                
                for col_idx in range(1, 8):
                    cell = ws.cell(row=row_idx, column=col_idx)
                    cell.border = border_data
                    cell.font = Font(name='Segoe UI', size=9, color=color_text_dark)
                    if fill_row.fill_type:
                        cell.fill = fill_row
                    
                    if col_idx == 1:
                        cell.alignment = Alignment(horizontal='center', vertical='center')
                    elif col_idx == 2:
                        cell.alignment = Alignment(horizontal='left', vertical='center')
                    elif col_idx == 3:
                        cell.alignment = Alignment(horizontal='right', vertical='center')
                        cell.number_format = '#,##0'
                    elif col_idx == 4:
                        cell.alignment = Alignment(horizontal='right', vertical='center')
                        cell.number_format = '$#,##0'
                    elif col_idx == 5:
                        cell.alignment = Alignment(horizontal='center', vertical='center')
                    else:
                        cell.alignment = Alignment(horizontal='center', vertical='center')
                
                ws.row_dimensions[row_idx].height = 22
                row_idx += 1
                
            # Fila de Totales
            ws.cell(row=row_idx, column=2, value="TOTAL")
            ws.cell(row=row_idx, column=3, value=total_vales)
            ws.cell(row=row_idx, column=4, value=total_monto)
            
            # Doble línea contable inferior y línea simple superior
            accounting_border = Border(
                top=Side(style='thin', color='0F172A'),
                bottom=Side(style='double', color='0F172A'),
                left=Side(style='thin', color=color_border_light),
                right=Side(style='thin', color=color_border_light)
            )
            fill_total = PatternFill(start_color=color_total_bg, end_color=color_total_bg, fill_type='solid')
            
            for col_idx in range(1, 8):
                cell = ws.cell(row=row_idx, column=col_idx)
                cell.font = Font(name='Segoe UI', size=9, bold=True, color=color_text_dark)
                cell.border = accounting_border
                cell.fill = fill_total
                
                if col_idx == 2:
                    cell.alignment = Alignment(horizontal='left', vertical='center')
                elif col_idx == 3:
                    cell.alignment = Alignment(horizontal='right', vertical='center')
                    cell.number_format = '#,##0'
                elif col_idx == 4:
                    cell.alignment = Alignment(horizontal='right', vertical='center')
                    cell.number_format = '$#,##0'
                else:
                    cell.alignment = Alignment(horizontal='center', vertical='center')
            
            ws.row_dimensions[row_idx].height = 26
            
            # Auto-ajustar el ancho de las columnas omitiendo las primeras filas (banners)
            for col in ws.columns:
                max_len = 0
                col_letter = get_column_letter(col[0].column)
                for cell in col:
                    if cell.row in [1, 2, 3, 4]:  # Omitir títulos
                        continue
                    val_str = str(cell.value or '')
                    # Si es valor monetario formatearlo para calcular largo real
                    if cell.column == 4 and isinstance(cell.value, (int, float)):
                        val_str = f"${cell.value:,.0f}"
                    if len(val_str) > max_len:
                        max_len = len(val_str)
                # Establecer ancho mínimo
                ws.column_dimensions[col_letter].width = max(max_len + 5, 14)
                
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
