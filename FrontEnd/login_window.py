# -*- coding: utf-8 -*-
"""
Ventana de Login - Autenticación de Administrador.

Conecta directamente con PostgreSQL utilizando SQLAlchemy y autentica de forma segura 
a los administradores corporativos utilizando hashes criptográficos.
"""
import sys
import os
from datetime import datetime
from PyQt6.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QLabel, 
                             QLineEdit, QPushButton, QMessageBox)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont, QIcon, QPixmap

# Agregar la ruta raíz al path para permitir importaciones limpias de submódulos en desarrollo/producción
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from config import settings
from config.database import SessionLocal
from database.administrador_repo import AdministradorRepository
from sqlalchemy.exc import OperationalError

from utils import get_logger
logger = get_logger(__name__)

class LoginWindow(QDialog):
    """
    Clase que representa la ventana de diálogo de Autenticación (Login) en PyQt6.
    
    Esta interfaz restringe el acceso no autorizado al panel administrativo de casino.
    Está diseñada bajo una estética profesional nocturna ("Twilight Dark Slate Blue")
    y ofrece una excelente usabilidad táctil y física.
    
    Atributos:
        usuario_autenticado (Administrador): Instancia del modelo Administrador una vez validado con éxito; None si no está autenticado.
    """
    def __init__(self, parent=None):
        """
        Inicializa la ventana de login, aplicando estilos QSS explícitos, dimensiones,
        modalidad y cargando los recursos de logotipo e icono de ventana de forma compatible.
        """
        super().__init__(parent)
        self.setWindowTitle("Casino Salmones Antártica - Login")
        self.setGeometry(100, 100, 600, 400)
        self.setModal(True)  # Bloquea la interacción con otras ventanas secundarias hasta resolverse
        self.usuario_autenticado = None
        
        # --- RESOLUCIÓN DE RUTA DE ASSETS (COMPATIBILIDAD CON PYINSTALLER) ---
        # Si la aplicación se ejecuta compilada por PyInstaller (.exe), sys.frozen será True
        # y la ruta temporal de desempaquetado de assets estará en sys._MEIPASS.
        if getattr(sys, 'frozen', False) and hasattr(sys, '_MEIPASS'):
            ruta_base = sys._MEIPASS
        else:
            ruta_base = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
            
        ruta_icon = os.path.join(ruta_base, "images", settings.ICON_FILENAME)
        if os.path.exists(ruta_icon):
            self.setWindowIcon(QIcon(ruta_icon))
        
        # --- HOJA DE ESTILO EN CASCADA (QSS) ---
        # Define la interfaz visual Twilight Dark, contrastes de texto y personaliza
        # el diseño de ventanas de alerta (QMessageBox) para evitar desajustes del SO.
        self.setStyleSheet("""
            QDialog {
                background-color: #0f172a; /* Twilight Dark slate blue */
            }
            QLabel {
                color: #cbd5e1; /* Soft slate gray text */
                font-family: 'Segoe UI', Arial, sans-serif;
            }
            QLabel#lbl_titulo {
                color: #ffffff;
                font-size: 24px;
                font-weight: bold;
                margin-bottom: 2px;
            }
            QLabel#lbl_subtitulo {
                color: #38bdf8; /* sky blue accent */
                font-size: 12px;
                font-weight: bold;
            }
            QLineEdit {
                color: #f8fafc;
                background-color: #1e293b; /* Dark slate input */
                border: 1px solid #475569;
                border-radius: 8px;
                padding: 10px 14px;
                font-size: 13px;
            }
            QLineEdit:focus {
                border-color: #38bdf8; /* Glowing focus ring */
                background-color: #0f172a;
            }
            QPushButton#btn_login {
                background-color: #0284c7; /* Sky blue primary button */
                color: #ffffff;
                border: none;
                border-radius: 8px;
                font-size: 13px;
                font-weight: bold;
            }
            QPushButton#btn_login:hover {
                background-color: #0ea5e9;
            }
            QPushButton#btn_login:pressed {
                background-color: #0369a1;
            }
            QPushButton#btn_cancelar {
                background-color: transparent;
                color: #94a3b8;
                border: 1px solid #475569;
                border-radius: 8px;
                font-size: 13px;
                font-weight: bold;
            }
            QPushButton#btn_cancelar:hover {
                color: #ef4444;
                border-color: #ef4444;
                background-color: #271c1c;
            }
            /* QMessageBox Styling (Para corregir contrastes y bordes en Login) */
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
                padding: 8px 24px;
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
        """)
        
        self.initUI()
    
    def initUI(self):
        """
        Construye la estructura jerárquica de layouts y widgets de la interfaz.
        
        Utiliza un QVBoxLayout central con márgenes de respiro amplios, e introduce campos 
        de entrada para Usuario y Contraseña con atajos de teclado rápidos (Return Key).
        """
        layout = QVBoxLayout()
        layout.setSpacing(15)
        layout.setContentsMargins(40, 45, 40, 45)
        
        # --- CARGAR EL LOGO CORPORATIVO ---
        logo_label = QLabel()
        logo_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        if getattr(sys, 'frozen', False) and hasattr(sys, '_MEIPASS'):
            ruta_base = sys._MEIPASS
        else:
            ruta_base = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
            
        ruta_logo = os.path.join(ruta_base, "images", settings.LOGO_FILENAME)
        if os.path.exists(ruta_logo):
            pixmap = QPixmap(ruta_logo)
            pixmap_scaled = pixmap.scaledToWidth(320, Qt.TransformationMode.SmoothTransformation)
            logo_label.setPixmap(pixmap_scaled)
        else:
            # Fallback en caso de que no exista el archivo gráfico
            logo_label.setText("SALMONES ANTÁRTICA")
            logo_label.setObjectName("lbl_titulo")
            logo_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(logo_label)
        
        # --- SUBTÍTULO DE LA APLICACIÓN ---
        subtitulo = QLabel("Casino & SAP Administration Suite")
        subtitulo.setObjectName("lbl_subtitulo")
        subtitulo.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(subtitulo)
        
        layout.addSpacing(15)
        
        # --- CAMPO DE USUARIO ---
        label_usuario = QLabel("Usuario:")
        label_usuario.setFont(QFont("Segoe UI", 10, QFont.Weight.Bold))
        self.input_usuario = QLineEdit()
        self.input_usuario.setPlaceholderText("Nombre de usuario contable")
        self.input_usuario.setMinimumHeight(44)
        self.input_usuario.setFont(QFont("Segoe UI", 10))
        # Atajo: presionar Enter en el input ejecuta directamente la autenticación
        self.input_usuario.returnPressed.connect(self.autenticar)
        layout.addWidget(label_usuario)
        layout.addWidget(self.input_usuario)
        
        # --- CAMPO DE CONTRASEÑA ---
        label_password = QLabel("Contraseña:")
        label_password.setFont(QFont("Segoe UI", 10, QFont.Weight.Bold))
        self.input_password = QLineEdit()
        self.input_password.setPlaceholderText("Ingrese contraseña contable")
        self.input_password.setMinimumHeight(44)
        self.input_password.setFont(QFont("Segoe UI", 10))
        self.input_password.setEchoMode(QLineEdit.EchoMode.Password) # Oculta caracteres
        self.input_password.returnPressed.connect(self.autenticar)
        layout.addWidget(label_password)
        layout.addWidget(self.input_password)
        
        layout.addSpacing(10)
        
        # --- BOTONERA INFERIOR ---
        layout_botones = QHBoxLayout()
        layout_botones.setSpacing(12)
        
        btn_login = QPushButton("Iniciar Sesión")
        btn_login.setObjectName("btn_login")
        btn_login.setMinimumHeight(48)
        btn_login.setFont(QFont("Segoe UI", 10, QFont.Weight.Bold))
        btn_login.clicked.connect(self.autenticar)
        layout_botones.addWidget(btn_login)
        
        btn_cancelar = QPushButton("Cancelar")
        btn_cancelar.setObjectName("btn_cancelar")
        btn_cancelar.setMinimumHeight(48)
        btn_cancelar.setFont(QFont("Segoe UI", 10, QFont.Weight.Bold))
        btn_cancelar.clicked.connect(self.reject) # Rechaza el QDialog cerrándolo inmediatamente
        layout_botones.addWidget(btn_cancelar)
        
        layout.addStretch() # Empuja los widgets hacia arriba
        layout.addLayout(layout_botones)
        
        self.setLayout(layout)
        
        # Enfocar por defecto el campo usuario al abrir el formulario
        self.input_usuario.setFocus()
    
    def autenticar(self):
        """
        Valida las credenciales ingresadas con la base de datos PostgreSQL.
        
        Flujo de Control:
            1. Obtiene y limpia los campos de texto.
            2. Inicia una sesión local transaccional mediante SessionLocal().
            3. Invoca la función del repositorio para verificar las claves criptográficamente.
            4. Si es correcto, actualiza el último acceso del administrador, guarda la referencia
               de la sesión y llama a 'accept()' cerrando el diálogo exitosamente.
               
        Manejo de Errores Críticos:
            - OperationalError: Captura fallos de conectividad con PostgreSQL (servidor apagado, credenciales erróneas),
              presentando una ventana emergente detallada con instrucciones de recuperación paso a paso.
        """
        usuario = self.input_usuario.text().strip()
        password = self.input_password.text().strip()
        
        if not usuario or not password:
            QMessageBox.warning(self, "Error", "Complete todos los campos")
            return
        
        try:
            db = SessionLocal()
            
            # Verificar si existe el usuario inicial configurado en .env y crearlo si no existe
            initial_user = os.environ.get("ADMIN_INITIAL_USER")
            initial_pass = os.environ.get("ADMIN_INITIAL_PASSWORD")
            if initial_user and initial_pass:
                try:
                    admin_check = AdministradorRepository.obtener_por_usuario(db, initial_user)
                    if not admin_check:
                        AdministradorRepository.crear_administrador(
                            db=db,
                            usuario=initial_user,
                            password=initial_pass,
                            nombre="Administrador Inicial",
                            email="admin@salmonesantartica.cl"
                        )
                        logger.info(f"Usuario inicial '{initial_user}' autocreado en la base de datos.")
                    else:
                        # Si el usuario ya existe, verificar si la contraseña coincide.
                        # Si cambiaron la contraseña en el .env, la actualizamos en la base de datos.
                        import bcrypt
                        if not bcrypt.checkpw(initial_pass.encode('utf-8'), admin_check.password.encode('utf-8')):
                            new_hash = bcrypt.hashpw(initial_pass.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')
                            admin_check.password = new_hash
                            db.commit()
                            logger.info(f"Contraseña de '{initial_user}' actualizada en base de datos para coincidir con .env.")
                except Exception as ex:
                    logger.error(f"Error al verificar/crear administrador inicial: {ex}")
            
            # Validación mediante hashing seguro en el repositorio
            if AdministradorRepository.validar_credenciales(db, usuario, password):
                admin = AdministradorRepository.obtener_por_usuario(db, usuario)
                
                # Actualizar el histórico de acceso
                AdministradorRepository.actualizar(
                    db, 
                    admin.id, 
                    fecha_ultimo_acceso=datetime.utcnow()
                )
                
                self.usuario_autenticado = admin
                db.close()
                
                QMessageBox.information(
                    self, 
                    "Bienvenido", 
                    f"Hola {admin.nombre}"
                )
                self.accept() # Cierra el diálogo con código de retorno Aceptado (QDialog.DialogCode.Accepted)
            else:
                QMessageBox.critical(self, "Error", "Usuario o password incorrectos")
                self.input_password.clear()
                self.input_usuario.setFocus()
        
        except OperationalError as e:
            QMessageBox.critical(
                self, 
                "Error de Conexion", 
                f"No se pudo conectar a PostgreSQL.\n\n{str(e)}\n\n"
                "Pasos recomendados:\n"
                "1. Verificar que PostgreSQL este ejecutandose\n"
                "2. Verificar credenciales en el archivo .env\n"
                "3. Ejecutar inicializacion: python init_db.py"
            )
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Error inesperado: {str(e)}")

