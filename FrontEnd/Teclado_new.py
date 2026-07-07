# -*- coding: utf-8 -*-
"""
Ventana Principal del Tótem - Interfaz de Autoservicio de Casino (Teclado Táctil).

Implementa la pantalla completa táctil del Totem, la gestión automática del protector
de pantalla giratorio con imágenes dinámicas, el control estricto de tiempos de inactividad
para resguardar datos, las validaciones atómicas en la base de datos de PostgreSQL,
y el envío directo cp850 RAW a las ticketeras térmicas POS de la empresa.
"""
import sys
import os
import subprocess
import ctypes
from datetime import datetime

# Asegurar que se puedan importar módulos locales
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from PyQt6.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout, 
                             QHBoxLayout, QLabel, QPushButton, QStackedWidget, 
                             QFrame, QComboBox, QDialog)
from PyQt6.QtCore import QTimer, Qt
from PyQt6.QtGui import QPixmap, QFont

# Importaciones de Base de Datos y Repositorios
from config.database import SessionLocal
from database.trabajador_repo import TrabajadorRepository
from database.colacion_repo import ColacionRepository
from database.vale_repo import ValeRepository
from utils import validar_rut_chileno, formatear_rut_chileno, enviar_a_impresora_fisica, get_logger

logger = get_logger(__name__)

# --- HOJA DE ESTILO (QSS) PARA FEEDBACK VISUAL ---
# Diseñada específicamente para pantallas táctiles de alta sensibilidad (Tótem).
# Los botones numéricos y de borrar tienen áreas de toque generosas (mínimo 100px)
# e indicadores de color al ser presionados.
ESTILO_TÓTEM = """
    QMainWindow {
        background-color: #f5f6f8;
    }
    
    QLabel {
        color: #2c3e50;
    }
    
    /* Botones Numéricos */
    QPushButton#tecla {
        color: #2c3e50;
        background-color: white;
        border: 1px solid #dcdfe6;
        font-size: 32px;
        font-weight: bold;
        border-radius: 8px;
        min-height: 100px;
    }
    QPushButton#tecla:hover {
        background-color: #f5f7fa;
        border-color: #c0c4cc;
    }
    QPushButton#tecla:pressed {
        background-color: #bbdefb; /* Azul claro al tocar */
        border: 2px solid #004d99;
    }
    
    /* Botón Borrar */
    QPushButton#tecla_borrar {
        color: #d32f2f;
        background-color: white;
        border: 1px solid #dcdfe6;
        font-size: 32px;
        font-weight: bold;
        border-radius: 8px;
        min-height: 100px;
    }
    QPushButton#tecla_borrar:hover {
        background-color: #ffebee;
        border-color: #ffcdd2;
    }
    QPushButton#tecla_borrar:pressed {
        background-color: #ffcdd2; /* Rojo claro al tocar */
    }

    /* Botón Aceptar */
    QPushButton#btn_aceptar {
        background-color: #004d99;
        border: none;
        border-radius: 8px;
        font-size: 26px;
        font-weight: bold;
        color: white;
        min-height: 90px;
    }
    QPushButton#btn_aceptar:hover {
        background-color: #0066cc;
    }
    QPushButton#btn_aceptar:pressed {
        background-color: #003366;
        padding-top: 5px; /* Efecto de hundimiento */
    }

    /* Selector de Comida (Combobox) */
    QComboBox {
        color: #2c3e50;
        background-color: white;
        border: 1px solid #dcdfe6;
        border-radius: 8px;
        padding: 15px;
        font-size: 20px;
        font-weight: bold;
        min-width: 300px;
    }
    QComboBox::drop-down {
        border: 0px;
    }
    QComboBox QAbstractItemView {
        color: #2c3e50;
        background-color: white;
        selection-background-color: #004d99;
        selection-color: white;
        outline: 0px;
    }
    
    /* Botón de Minuta Almuerzo */
    QPushButton#btn_minuta_almuerzo {
        background-color: #004d99;
        color: white;
        border-radius: 8px;
        font-size: 16px;
        font-weight: bold;
        padding: 10px;
        min-height: 50px;
        border: none;
    }
    QPushButton#btn_minuta_almuerzo:hover {
        background-color: #0066cc;
    }
    QPushButton#btn_minuta_almuerzo:pressed {
        background-color: #003366;
    }
    
    /* Botón de Minuta Sándwich */
    QPushButton#btn_minuta_sandwich {
        background-color: #d84315;
        color: white;
        border-radius: 8px;
        font-size: 16px;
        font-weight: bold;
        padding: 10px;
        min-height: 50px;
        border: none;
    }
    QPushButton#btn_minuta_sandwich:hover {
        background-color: #f4511e;
    }
    QPushButton#btn_minuta_sandwich:pressed {
        background-color: #b03a2e;
    }
"""

class MinutaDialog(QDialog):
    """
    Subdiálogo modal premium para la visualización del menú en el Tótem.
    
    Se muestra sin marcos de ventana (Frameless) para emular una aplicación nativa
    de kiosko, ofreciendo una visualización extendida (1150x850 px) de las imágenes 
    de los menús de almuerzo o sándwiches generados por la empresa.
    """
    def __init__(self, parent=None, tipo_menu="normal"):
        """
        Inicializa el diálogo modal de minuta.
        
        Parámetros:
            tipo_menu: 'normal' para el menú de almuerzo estándar, 'sandwich' para sándwiches alternativos.
        """
        super().__init__(parent)
        self.setWindowTitle("Minuta del Dia - " + ("Almuerzo" if tipo_menu == "normal" else "Sandwich"))
        self.setModal(True)
        
        # Eliminar bordes y barra de título estándar de Windows para modo Kiosko Puro
        self.setWindowFlags(Qt.WindowType.FramelessWindowHint | Qt.WindowType.Dialog)
        
        # Tamaño ajustado a la relación de aspecto 16:9 de las minutas para evitar espacios vacíos
        self.setMinimumSize(1150, 750)
        
        # Borde azul intenso y fondo oscuro premium a juego con las imágenes de la minuta
        self.setStyleSheet("""
            QDialog {
                background-color: #101726;
                border: 4px solid #004d99;
                border-radius: 16px;
            }
        """)
        
        layout = QVBoxLayout(self)
        layout.setContentsMargins(25, 25, 25, 25)
        layout.setSpacing(20)
        
        # Cargar imagen física del menú
        if getattr(sys, 'frozen', False):
            # En producción compilada (.exe), busca la carpeta images al lado del ejecutable
            dir_exe = os.path.dirname(os.path.abspath(sys.executable))
            ruta_images = os.path.join(dir_exe, 'images')
        else:
            # En desarrollo con python
            base_dir = os.path.dirname(os.path.abspath(__file__))
            ruta_raiz = os.path.abspath(os.path.join(base_dir, ".."))
            ruta_images = os.path.join(ruta_raiz, 'images')
        
        nombre_archivo = "minuta_normal.png" if tipo_menu == "normal" else "minuta_sandwich.png"
        foto_path = os.path.join(ruta_images, nombre_archivo)
        
        label_imagen = QLabel()
        label_imagen.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        if os.path.exists(foto_path):
            pix = QPixmap(foto_path)
            # Renderizado nítido optimizado en gran tamaño
            label_imagen.setPixmap(pix.scaled(1100, 700, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation))
        else:
            label_imagen.setText(f"Imagen {nombre_archivo} no encontrada.")
            label_imagen.setStyleSheet("font-size: 22px; color: red; font-weight: bold; border: none;")
            
        layout.addWidget(label_imagen)
        
        # Botón cerrar optimizado para pulsaciones táctiles
        btn_cerrar = QPushButton("Cerrar Minuta")
        btn_cerrar.setMinimumHeight(60)
        btn_cerrar.setStyleSheet("""
            QPushButton {
                background-color: #004d99;
                color: white;
                font-size: 20px;
                font-weight: bold;
                border-radius: 8px;
                border: none;
            }
            QPushButton:hover {
                background-color: #0066cc;
            }
            QPushButton:pressed {
                background-color: #003366;
            }
        """)
        btn_cerrar.clicked.connect(self.accept)
        layout.addWidget(btn_cerrar)

class TotemApp(QMainWindow):
    """
    Controlador central de la aplicación del Tótem de autoservicio para el casino.
    
    Propiedades:
        - Fuerza el despliegue a pantalla completa (FullScreen) para evitar intrusión del sistema operativo.
        - Timer de Inactividad (15 segundos): Regresa al protector si el usuario abandona la pantalla.
        - Protector de Pantalla: Rota automáticamente imágenes publicitarias y menús cada 8 segundos.
        - Auto-actualización diaria: Lanza en segundo plano de manera silenciosa las herramientas de actualización
          de minutas Word-Excel.
    """
    def __init__(self, usuario=None):
        """Inicializa las pantallas, timers y temporizadores del Kiosko de Autoservicio."""
        super().__init__()
        
        self.usuario = usuario  # Referencia al administrador
        
        # 1. Configuración de pantalla completa
        titulo = "Casino Salmones Antártica"
        if usuario:
            titulo += f" - Admin: {usuario.nombre}"
        self.setWindowTitle(titulo)
        
        self.setStyleSheet(ESTILO_TÓTEM)
        self.showFullScreen() # Modo Kiosko a pantalla completa

        # 2. Inicializar el Stack de vistas (Registro e Imágenes Rotativas)
        self.stack = QStackedWidget()
        self.setCentralWidget(self.stack)

        # 3. Temporizadores Críticos
        # Regresa de manera segura al protector en caso de abandono de sesión
        self.timer_inactividad = QTimer(self)
        self.timer_inactividad.setInterval(15000) # 15 segundos
        self.timer_inactividad.timeout.connect(self.activar_protector)

        # Rota de forma cíclica la publicidad/minutas del protector
        self.timer_rotacion = QTimer(self)
        self.timer_rotacion.setInterval(8000) # 8 segundos
        self.timer_rotacion.timeout.connect(self.rotar_menu)
        self.indice_menu = 0
        self.raw_rut = ""  # Acumulador numérico del RUT

        # 4. Configurar las interfaces
        self.setup_interfaz_registro()
        self.setup_protector_pantalla()

        # 5. Iniciar el ciclo de inactividad
        self.timer_inactividad.start()

        # 6. Monitoreo diario para auto-actualización silenciosa
        self.ultimo_dia_actualizacion = self.obtener_fecha_sistema_real()
        self.ejecutar_actualizador_silencioso()

        # Timer dedicado en segundo plano para verificar cambio de día cada 10 segundos
        self.timer_cambio_dia = QTimer(self)
        self.timer_cambio_dia.setInterval(10000) # 10 segundos
        self.timer_cambio_dia.timeout.connect(self.verificar_cambio_dia_manual)
        self.timer_cambio_dia.start()

    def setup_interfaz_registro(self):
        """Construye visualmente la pantalla interactiva principal del Tótem."""
        self.vista_registro = QWidget()
        layout_principal = QHBoxLayout(self.vista_registro)
        layout_principal.setContentsMargins(60, 60, 60, 60)

        # --- COLUMNA IZQUIERDA (Perfil del Trabajador y Servicio) ---
        col_izq = QVBoxLayout()
        bienvenido = QLabel("Bienvenido")
        bienvenido.setFont(QFont("Arial", 36, QFont.Weight.Bold))
        bienvenido.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        self.foto_usuario = QLabel()
        self.foto_usuario.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        # Cargar avatar en silueta azul de alta gama generado por IA
        if getattr(sys, 'frozen', False):
            # En producción compilada (.exe)
            dir_exe = os.path.dirname(os.path.abspath(sys.executable))
            avatar_path = os.path.join(dir_exe, 'images', 'avatar_placeholder.png')
        else:
            # En desarrollo
            base_dir = os.path.dirname(os.path.abspath(__file__))
            ruta_raiz = os.path.abspath(os.path.join(base_dir, ".."))
            avatar_path = os.path.join(ruta_raiz, 'images', 'avatar_placeholder.png')
        
        if os.path.exists(avatar_path):
            pix = QPixmap(avatar_path)
            self.foto_usuario.setPixmap(pix.scaled(250, 250, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation))
        else:
            self.foto_usuario.setText("👤")
            self.foto_usuario.setFont(QFont("Arial", 180))
            self.foto_usuario.setStyleSheet("color: #80c0ff; margin: 40px;")

        label_escoja = QLabel("Escoja su comida")
        label_escoja.setFont(QFont("Arial", 20, QFont.Weight.Bold))
        label_escoja.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.combo_servicio = QComboBox()
        self.combo_servicio.addItems(["ALMUERZO O CENA", "COLACION"])
        self.combo_servicio.currentIndexChanged.connect(self.reiniciar_timer)

        col_izq.addWidget(bienvenido)
        col_izq.addWidget(self.foto_usuario)
        col_izq.addWidget(label_escoja)
        col_izq.addWidget(self.combo_servicio)
        
        # Botones para mostrar minuta normal (almuerzo) y sándwich
        layout_minutas = QHBoxLayout()
        layout_minutas.setSpacing(10)
        
        self.btn_ver_almuerzo = QPushButton("Ver Minuta Almuerzo")
        self.btn_ver_almuerzo.setObjectName("btn_minuta_almuerzo")
        self.btn_ver_almuerzo.clicked.connect(lambda: self.mostrar_minuta("normal"))
        
        self.btn_ver_sandwich = QPushButton("Ver Minuta Sándwich")
        self.btn_ver_sandwich.setObjectName("btn_minuta_sandwich")
        self.btn_ver_sandwich.clicked.connect(lambda: self.mostrar_minuta("sandwich"))
        
        layout_minutas.addWidget(self.btn_ver_almuerzo)
        layout_minutas.addWidget(self.btn_ver_sandwich)
        
        col_izq.addSpacing(15)
        col_izq.addLayout(layout_minutas)
        col_izq.addStretch()

        # --- LÍNEA DIVISORIA ESTÉTICA ---
        linea = QFrame()
        linea.setFrameShape(QFrame.Shape.VLine)
        linea.setStyleSheet("color: #d9d9d9;")

        # --- COLUMNA DERECHA (Teclado Numérico del RUT) ---
        col_der = QVBoxLayout()
        label_rut = QLabel("Ingrese su R.U.T")
        label_rut.setFont(QFont("Arial", 36, QFont.Weight.Bold))
        label_rut.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.display_rut = QLabel("")
        self.display_rut.setStyleSheet("""
            background-color: #f2f2f2; border: 1px solid #d9d9d9;
            font-size: 52px; font-weight: bold; color: #333;
            padding: 20px; border-radius: 10px; margin-bottom: 5px;
        """)
        self.display_rut.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.display_rut.setMinimumHeight(120)

        # Label para status (Feedback cromático: Verde = Éxito, Rojo = Denegado)
        self.label_status = QLabel("")
        self.label_status.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.label_status.setFont(QFont("Arial", 18, QFont.Weight.Bold))
        self.label_status.setMinimumHeight(60)
        self.label_status.setStyleSheet("color: transparent; background-color: transparent; border: none; margin-bottom: 10px;")

        # Matriz del Teclado Numérico (Guardado en self.grid_widget para control dinámico)
        self.grid_widget = QWidget()
        layout_grid = QVBoxLayout(self.grid_widget)
        layout_grid.setSpacing(10)

        botones = [
            ['1', '2', '3'],
            ['4', '5', '6'],
            ['7', '8', '9'],
            ['K', '0', '⬅']
        ]

        for fila in botones:
            h_layout = QHBoxLayout()
            for texto in fila:
                btn = QPushButton(texto)
                if texto == '⬅':
                    btn.setObjectName("tecla_borrar")
                else:
                    btn.setObjectName("tecla")
                btn.clicked.connect(lambda ch, t=texto: self.tecla_presionada(t))
                h_layout.addWidget(btn)
            layout_grid.addLayout(h_layout)

        self.btn_aceptar = QPushButton("Aceptar")
        self.btn_aceptar.setObjectName("btn_aceptar")
        self.btn_aceptar.clicked.connect(self.procesar_aceptar)

        # Contenedor de Doble Confirmación "¿ERES TÚ?"
        self.confirmacion_widget = QWidget()
        layout_conf = QVBoxLayout(self.confirmacion_widget)
        layout_conf.setSpacing(15)
        layout_conf.setContentsMargins(10, 10, 10, 10)
        
        self.lbl_confirmacion = QLabel("¿ERES TÚ?\n\nCATALINA ANTONIA")
        self.lbl_confirmacion.setFont(QFont("Arial", 22, QFont.Weight.Bold))
        self.lbl_confirmacion.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.lbl_confirmacion.setWordWrap(True)
        self.lbl_confirmacion.setStyleSheet("color: #004d99; background-color: #e8f0fe; border: 2px solid #b3d7ff; border-radius: 8px; padding: 20px;")
        
        btn_si = QPushButton("SÍ, SOY YO")
        btn_si.setObjectName("btn_si")
        btn_si.setMinimumHeight(80)
        btn_si.setFont(QFont("Arial", 20, QFont.Weight.Bold))
        btn_si.setStyleSheet("""
            QPushButton {
                background-color: #2e7d32;
                color: white;
                border-radius: 8px;
                border: none;
            }
            QPushButton:hover {
                background-color: #388e3c;
            }
            QPushButton:pressed {
                background-color: #1b5e20;
            }
        """)
        btn_si.clicked.connect(self.confirmar_transaccion)
        
        btn_no = QPushButton("NO, CORREGIR")
        btn_no.setObjectName("btn_no")
        btn_no.setMinimumHeight(80)
        btn_no.setFont(QFont("Arial", 20, QFont.Weight.Bold))
        btn_no.setStyleSheet("""
            QPushButton {
                background-color: #c62828;
                color: white;
                border-radius: 8px;
                border: none;
            }
            QPushButton:hover {
                background-color: #d32f2f;
            }
            QPushButton:pressed {
                background-color: #b71c1c;
            }
        """)
        btn_no.clicked.connect(self.cancelar_transaccion)
        
        layout_conf.addWidget(self.lbl_confirmacion)
        layout_conf.addWidget(btn_si)
        layout_conf.addWidget(btn_no)
        self.confirmacion_widget.hide()

        col_der.addWidget(label_rut)
        col_der.addWidget(self.display_rut)
        col_der.addWidget(self.label_status)
        col_der.addWidget(self.grid_widget)
        col_der.addWidget(self.confirmacion_widget)
        col_der.addStretch()
        col_der.addWidget(self.btn_aceptar)

        layout_principal.addLayout(col_izq, 1)
        layout_principal.addWidget(linea)
        layout_principal.addLayout(col_der, 1)

        self.stack.addWidget(self.vista_registro)

    def setup_protector_pantalla(self):
        """Pantalla de espera rotativa que muestra imágenes publicitarias y del menú del día."""
        self.vista_protector = QLabel()
        self.vista_protector.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.vista_protector.setStyleSheet("background-color: black;")
        self.stack.addWidget(self.vista_protector)

    # --- LÓGICA DE CONTROL ---

    def tecla_presionada(self, t):
        """Captura los dígitos presionados en el teclado virtual táctil."""
        self.reiniciar_timer()
        if t == '⬅':
            self.raw_rut = self.raw_rut[:-1]
        elif len(self.raw_rut) < 9:
            self.raw_rut += str(t)
            
        # Formatear el display mostrando el guión dinámicamente: ej. 19283748-K
        if len(self.raw_rut) == 0:
            self.display_rut.setText("")
        elif len(self.raw_rut) == 1:
            self.display_rut.setText(self.raw_rut)
        else:
            formato = f"{self.raw_rut[:-1]}-{self.raw_rut[-1]}"
            self.display_rut.setText(formato.upper())

    def reiniciar_timer(self):
        """Restablece el temporizador de inactividad de 15 segundos."""
        self.timer_inactividad.start()

    def mostrar_minuta(self, tipo_menu):
        """Despliega la ventana emergente con la imagen de la minuta."""
        self.reiniciar_timer()
        dialogo = MinutaDialog(self, tipo_menu)
        dialogo.exec()

    def mostrar_error(self, mensaje):
        """Despliega un aviso rojo de error en pantalla y limpia después de 3 segundos."""
        self.label_status.setText(f"ERROR: {mensaje}")
        self.label_status.setStyleSheet("""
            color: #c62828;
            background-color: #ffebee;
            border: 2px solid #ef9a9a;
            border-radius: 5px;
            padding: 5px;
            margin-bottom: 10px;
        """)
        QTimer.singleShot(3000, self.limpiar_status)

    def mostrar_exito(self, mensaje):
        """Despliega un aviso verde en pantalla y limpia después de 3 segundos."""
        self.label_status.setText(f"{mensaje}")
        self.label_status.setStyleSheet("""
            color: #2e7d32;
            background-color: #e8f5e9;
            border: 2px solid #a5d6a7;
            border-radius: 5px;
            padding: 5px;
            margin-bottom: 10px;
        """)
        QTimer.singleShot(3000, self.limpiar_status)

    def limpiar_status(self):
        """Limpia el panel de avisos visuales regresando a su estado neutral."""
        self.label_status.setText("")
        self.label_status.setStyleSheet("color: transparent; background-color: transparent; border: none; margin-bottom: 10px;")
        self.display_rut.setText("")
        self.raw_rut = ""
        
        # Resetear el teclado y la confirmación
        if hasattr(self, 'confirmacion_widget'):
            self.confirmacion_widget.hide()
        if hasattr(self, 'grid_widget'):
            self.grid_widget.show()
        if hasattr(self, 'btn_aceptar'):
            self.btn_aceptar.show()
            self.btn_aceptar.setEnabled(True)
            self.btn_aceptar.setText("Aceptar")

    def procesar_aceptar(self):
        """
        Valida el RUT en PostgreSQL y muestra la pantalla de confirmación "¿ERES TÚ?".
        """
        raw_rut = self.display_rut.text().strip()
        if raw_rut == "": 
            return
        
        self.btn_aceptar.setEnabled(False)
        self.btn_aceptar.setText("PROCESANDO...")
        self.reiniciar_timer()
        
        servicio_nombre = self.combo_servicio.currentText()
        
        # 1. Validar formato y checksum matemático del RUT
        if not validar_rut_chileno(raw_rut):
            self.mostrar_error("R.U.T. NO VALIDO")
            return
            
        rut_formateado = formatear_rut_chileno(raw_rut)
        
        db = SessionLocal()
        try:
            # 2. Buscar trabajador y su respectiva imputación de centro de costo (SAP)
            trabajador, area = TrabajadorRepository.obtener_con_area(db, rut_formateado)
            
            if not trabajador:
                self.mostrar_error("R.U.T. NO REGISTRADO")
                return
                
            if trabajador.estado != 1:
                self.mostrar_error("TRABAJADOR INACTIVO")
                return
                
            # 3. Resolver la colación seleccionada en el combo box
            colacion = ColacionRepository.obtener_por_descripcion(db, servicio_nombre)
            if not colacion:
                self.mostrar_error("SERVICIO NO DISPONIBLE EN BD")
                return
                
            # 4. Validar si ya retiró la colación hoy
            if ValeRepository.trabajador_tiene_vale_hoy(db, trabajador.rut):
                self.mostrar_error("YA RETIRO ESTE SERVICIO HOY")
                return
                
            # Si pasa todas las validaciones, procedemos a mostrar la confirmación
            self.confirm_trabajador = trabajador
            self.confirm_area = area
            self.confirm_colacion = colacion
            
            partes_nombre = [trabajador.nombres, trabajador.apellido_p, trabajador.apellido_m]
            nombre_completo = " ".join([p for p in partes_nombre if p]).upper()
            
            self.lbl_confirmacion.setText(f"¿ERES TÚ?\n\n{nombre_completo}")
            
            # Ocultar teclado y botón "Aceptar" principal
            self.grid_widget.hide()
            self.btn_aceptar.hide()
            
            # Mostrar panel de confirmación "¿ERES TÚ?"
            self.confirmacion_widget.show()
            
        except Exception as e:
            logger.error(f"Error al procesar RUT en el tótem: {e}", exc_info=True)
            self.mostrar_error("ERROR AL ACCEDER A LA BASE DE DATOS")
        finally:
            db.close()

    def confirmar_transaccion(self):
        """Confirma la identidad del trabajador y emite el vale de consumo."""
        self.reiniciar_timer()
        if not hasattr(self, 'confirm_trabajador') or not self.confirm_trabajador:
            self.mostrar_error("NO HAY TRANSACCION ACTIVA")
            return
            
        db = SessionLocal()
        try:
            # Registrar el vale en la base de datos
            vale = ValeRepository.registrar_vale(
                db, 
                self.confirm_trabajador.rut, 
                self.confirm_colacion.codigo_c, 
                self.confirm_area.codigo_a
            )
            
            # Imprimir ticket (consola / físico) - se emite en sistema pase lo que pase con la impresora
            self.imprimir_ticket_simulado(
                self.confirm_trabajador, 
                self.confirm_area, 
                self.confirm_colacion, 
                vale
            )
            
            # Mostrar éxito con nombre
            partes_nombre = [self.confirm_trabajador.nombres, self.confirm_trabajador.apellido_p]
            nombre_corto = " ".join([p for p in partes_nombre if p]).upper()
            
            # Restaurar la vista e informar
            self.limpiar_status()
            self.mostrar_exito(f"¡VALE EMITIDO: PROVECHO {nombre_corto}!")
            
            # Limpiar los atributos temporales
            self.confirm_trabajador = None
            self.confirm_area = None
            self.confirm_colacion = None
            
        except Exception as e:
            logger.error(f"Error al confirmar transacción: {e}", exc_info=True)
            self.mostrar_error("ERROR AL REGISTRAR VALE")
        finally:
            db.close()

    def cancelar_transaccion(self):
        """Cancela la transacción actual y vuelve a mostrar el teclado numérico."""
        self.reiniciar_timer()
        self.limpiar_status()

    def imprimir_ticket_simulado(self, trabajador, area, colacion, vale) -> bool:
        """
        Formatea el cupón contable del casino según la especificación legacy de la empresa.
        
        Nomenclatura:
            - Formatea el RUT del trabajador sin puntos visuales ("18237482-1").
            - Codifica en 'cp850' para garantizar compatibilidad nativa con ticketeras.
            - Envía el comando estándar ESC/POS de corte de papel (cut command) al final.
        """
        # Formatear el RUT sin puntos: "21.378.026-3" -> "21378026-3"
        rut_sin_puntos = trabajador.rut.replace(".", "")
        
        # Nombre completo en mayúsculas excluyendo apellido materno para formato de ticket
        partes_nombre = [trabajador.nombres, trabajador.apellido_p]
        nombre_completo = " ".join([p for p in partes_nombre if p]).upper()
        
        # Area/Centro
        nombre_area = area.nombre or area.detalle
        
        # Fechas y Horas del vale
        fecha_str = vale.fecha.strftime('%d-%m-%Y')
        hora_str = vale.fecha.strftime('%H:%M')
        
        lineas_ticket = [
            "          Salmones Antártica S.A.",
            "",
            f"              {colacion.descripcion.upper()}",
            "",
            f"Area     : {nombre_area}",
            f"R.U.T    : {rut_sin_puntos}",
            f"Nombre   : {nombre_completo}",
            "Cantidad: 1",
            f"Fecha    : {fecha_str}",
            "",
            f"Hora: {hora_str}",
            "-----------------------------------"
        ]
        
        texto_ticket = "\n".join(lineas_ticket)
        print("\n" + texto_ticket + "\n")
        logger.info(f"Ticket simulado en consola para {trabajador.rut} - Ticket ID: {vale.codigo_t}")
        
        # Intentar impresión física real si está configurado el nombre de la impresora en .env
        nombre_impresora = os.getenv("IMPRESORA_TICKET")
        if nombre_impresora:
            logger.info(f"Intentando enviar ticket a impresora física: '{nombre_impresora}'")
            # Agregamos comandos estándar de corte de papel al final de la impresión (ESC/POS: line feeds + cut command)
            texto_impresion = texto_ticket + "\n\n\n\n\n\x1dV\x01"
            exito = enviar_a_impresora_fisica(nombre_impresora, texto_impresion)
            if exito:
                logger.info(f"Impresión física completada en la impresora '{nombre_impresora}'.")
                return True
            else:
                logger.error(f"No se pudo completar la impresión en '{nombre_impresora}'.")
                return False
        return True

    def activar_protector(self):
        """Activa el modo protector de pantalla en el StackWidget."""
        self.stack.setCurrentWidget(self.vista_protector)
        self.rotar_menu()
        self.timer_rotacion.start()
        
        # Verificar si cambió el día para lanzar auto-actualización diaria
        hoy = self.obtener_fecha_sistema_real()
        if hoy != self.ultimo_dia_actualizacion:
            print(f"\n[SISTEMA] Cambio de dia detectado en protector (Hoy: {hoy} | Ultimo: {self.ultimo_dia_actualizacion}). Ejecutando actualizador...")
            logger.info("Cambio de dia detectado en protector. Lanzando auto-actualizacion silenciosa...")
            self.ultimo_dia_actualizacion = hoy
            self.ejecutar_actualizador_silencioso()

    def rotar_menu(self):
        """Rota cíclicamente los elementos multimedia del protector de pantalla."""
        # Verificar si cambió el día para lanzar auto-actualización diaria en caliente
        hoy = self.obtener_fecha_sistema_real()
        if hoy != self.ultimo_dia_actualizacion:
            print(f"\n[SISTEMA] Cambio de dia detectado en rotacion de protector (Hoy: {hoy} | Ultimo: {self.ultimo_dia_actualizacion}). Ejecutando actualizador...")
            logger.info("Cambio de dia detectado en rotacion de protector. Lanzando auto-actualizacion silenciosa...")
            self.ultimo_dia_actualizacion = hoy
            self.ejecutar_actualizador_silencioso()

        if getattr(sys, 'frozen', False):
            # En producción compilada (.exe)
            dir_exe = os.path.dirname(os.path.abspath(sys.executable))
            ruta_images = os.path.join(dir_exe, 'images')
        else:
            base_dir = os.path.dirname(os.path.abspath(__file__))
            ruta_raiz = os.path.abspath(os.path.join(base_dir, ".."))
            ruta_images = os.path.join(ruta_raiz, 'images')
        
        fotos = ["bienvenidos.png", "minuta_normal.png", "minuta_sandwich.png"]
        foto_path = os.path.join(ruta_images, fotos[self.indice_menu % len(fotos)])
        
        if os.path.exists(foto_path):
            pix = QPixmap(foto_path)
            self.vista_protector.setPixmap(pix.scaled(
                self.size(), Qt.AspectRatioMode.KeepAspectRatio, 
                Qt.TransformationMode.SmoothTransformation))
        
        self.indice_menu = (self.indice_menu + 1) % len(fotos)

    def mousePressEvent(self, event):
        """Despierta la pantalla del protector de pantalla al ser tocada en cualquier área."""
        if self.stack.currentWidget() == self.vista_protector:
            self.stack.setCurrentWidget(self.vista_registro)
            self.timer_rotacion.stop()
            self.display_rut.setText("")
            self.raw_rut = ""
        self.reiniciar_timer()

    def obtener_fecha_sistema_real(self):
        """Obtiene la fecha actual del sistema directamente del kernel de Windows, evitando caché de Python."""
        try:
            from datetime import date
            class SYSTEMTIME(ctypes.Structure):
                _fields_ = [
                    ("wYear", ctypes.c_ushort),
                    ("wMonth", ctypes.c_ushort),
                    ("wDayOfWeek", ctypes.c_ushort),
                    ("wDay", ctypes.c_ushort),
                    ("wHour", ctypes.c_ushort),
                    ("wMinute", ctypes.c_ushort),
                    ("wSecond", ctypes.c_ushort),
                    ("wMilliseconds", ctypes.c_ushort)
                ]
            sys_time = SYSTEMTIME()
            ctypes.windll.kernel32.GetLocalTime(ctypes.byref(sys_time))
            return date(sys_time.wYear, sys_time.wMonth, sys_time.wDay)
        except Exception as e:
            logger.error(f"Error al obtener fecha real del sistema con ctypes: {e}")
            return datetime.now().date()

    def verificar_cambio_dia_manual(self):
        """Verifica de forma dedicada si cambió la fecha del sistema para auto-actualizar."""
        hoy = self.obtener_fecha_sistema_real()
        print(f"[DEBUG TIMER] Ticking... Hoy del PC: {hoy} | Ultimo guardado: {self.ultimo_dia_actualizacion}", flush=True)
        if hoy != self.ultimo_dia_actualizacion:
            print(f"\n[SISTEMA] Cambio de fecha detectado por timer dedicado (Hoy: {hoy} | Ultimo: {self.ultimo_dia_actualizacion}). Ejecutando actualizador...", flush=True)
            logger.info(f"Cambio de dia detectado en timer dedicado. Ejecutando actualizador silencioso...")
            self.ultimo_dia_actualizacion = hoy
            self.ejecutar_actualizador_silencioso()

    def obtener_ruta_actualizador(self):
        """Localiza de forma robusta la herramienta actualizadora (dev/prod)."""
        if getattr(sys, 'frozen', False):
            # En producción compilada, buscar en dos posibles ubicaciones:
            dir_exe = os.path.dirname(os.path.abspath(sys.executable))
            # Caso A: Instalación limpia en C:\CasinoSalmones\ (carpeta hermana)
            ruta_instalador = os.path.abspath(os.path.join(dir_exe, "..", "..", "compilado_actualizador", "Casino_Actualizador", "Casino_Actualizador.exe"))
            if os.path.exists(ruta_instalador):
                return ruta_instalador
            # Caso B: Ejecución directa desde la carpeta dist/ de desarrollo
            ruta_local = os.path.join(dir_exe, "Casino_Actualizador.exe")
            if os.path.exists(ruta_local):
                return ruta_local
        else:
            # En desarrollo, localiza actualizar_todo.py
            dir_actual = os.path.dirname(os.path.abspath(__file__))
            ruta_dev = os.path.abspath(os.path.join(dir_actual, "..", "actualizar_todo.py"))
            if os.path.exists(ruta_dev):
                return ruta_dev
        return None

    def ejecutar_actualizador_silencioso(self):
        """Lanza el subproceso actualizador de minutas en segundo plano sin congelar la interfaz gráfica."""
        ruta = self.obtener_ruta_actualizador()
        if not ruta:
            logger.warning("No se encontro el actualizador para auto-refrescar la pantalla.")
            return
            
        try:
            logger.info(f"Auto-actualizando minutas de forma silenciosa usando: {ruta}")
            dir_actualizador = os.path.dirname(ruta)
            log_path = os.path.join(dir_actualizador, "actualizador_salida.log")
            
            try:
                f_log = open(log_path, "a", encoding="utf-8")
                f_log.write(f"\n--- EJECUCION DE ACTUALIZADOR: {datetime.now()} ---\n")
                f_log.flush()
            except Exception:
                f_log = subprocess.DEVNULL

            if ruta.endswith(".exe"):
                # Ejecutar de forma invisible en Windows (sin ventana de comandos)
                startupinfo = subprocess.STARTUPINFO()
                startupinfo.dwFlags |= subprocess.STARTF_USESHOWWINDOW
                subprocess.Popen([ruta], startupinfo=startupinfo, creationflags=subprocess.CREATE_NO_WINDOW, cwd=dir_actualizador, stdout=f_log, stderr=f_log)
            else:
                # Ejecutar con el binario del entorno virtual local en desarrollo
                python_exe = os.path.abspath(os.path.join(dir_actualizador, "venv", "Scripts", "python.exe"))
                if os.path.exists(python_exe):
                    subprocess.Popen([python_exe, ruta], creationflags=subprocess.CREATE_NO_WINDOW, cwd=dir_actualizador, stdout=f_log, stderr=f_log)
        except Exception as e:
            logger.error(f"Error al auto-actualizar minutas: {e}")

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = TotemApp()
    window.show()
    sys.exit(app.exec())
