# -*- coding: utf-8 -*-
"""
PUNTO DE ENTRADA EXCLUSIVO DEL SISTEMA DE INFORMES (FINANZAS & SAP)

Controla el acceso al módulo de consultas contables e informes para SAP.
Valida las credenciales exclusivas ("informe" / "informe123") antes de 
conceder privilegios para cargar el panel de reportería y exportación a Excel.
"""
import sys
import os
from datetime import datetime

# Agregar la ruta raíz del proyecto para resolver importaciones relativas
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from PyQt6.QtWidgets import QApplication, QMessageBox, QDialog, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit, QPushButton
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont, QIcon, QPixmap
from FrontEnd.reportes_main_window import ReportesMainWindow
from utils import get_logger
from config import settings

logger = get_logger(__name__)

# --- HOJA DE ESTILO EN CASCADA (QSS) PARA LOGIN DE INFORMES ---
ESTILO_LOGIN = """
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
    /* QMessageBox Styling */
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
"""

class LoginReportesWindow(QDialog):
    """
    Diálogo modal de Login exclusivo para el Módulo de Informes SAP.
    """
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Casino Salmones Antártica - Acceso a Informes")
        self.setGeometry(100, 100, 600, 400)
        self.setModal(True)
        self.setStyleSheet(ESTILO_LOGIN)
        
        # --- CARGAR EL ICONO ---
        if getattr(sys, 'frozen', False) and hasattr(sys, '_MEIPASS'):
            ruta_base = sys._MEIPASS
        else:
            ruta_base = os.path.dirname(os.path.abspath(__file__))
            
        ruta_icon = os.path.join(ruta_base, "images", settings.ICON_FILENAME)
        if os.path.exists(ruta_icon):
            self.setWindowIcon(QIcon(ruta_icon))
            
        self.initUI()
        
    def initUI(self):
        layout = QVBoxLayout()
        layout.setSpacing(15)
        layout.setContentsMargins(40, 45, 40, 45)
        
        # --- CARGAR EL LOGO CORPORATIVO ---
        logo_label = QLabel()
        logo_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        if getattr(sys, 'frozen', False) and hasattr(sys, '_MEIPASS'):
            ruta_base = sys._MEIPASS
        else:
            ruta_base = os.path.dirname(os.path.abspath(__file__))
            
        ruta_logo = os.path.join(ruta_base, "images", settings.LOGO_FILENAME)
        if os.path.exists(ruta_logo):
            pixmap = QPixmap(ruta_logo)
            pixmap_scaled = pixmap.scaledToWidth(320, Qt.TransformationMode.SmoothTransformation)
            logo_label.setPixmap(pixmap_scaled)
        else:
            logo_label.setText("SALMONES ANTÁRTICA")
            logo_label.setObjectName("lbl_titulo")
            logo_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(logo_label)
        
        # --- SUBTÍTULO DE LA APLICACIÓN ---
        subtitulo = QLabel("Casino & SAP Reports Suite")
        subtitulo.setObjectName("lbl_subtitulo")
        subtitulo.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(subtitulo)
        
        layout.addSpacing(15)
        
        # --- CAMPO DE USUARIO ---
        label_usuario = QLabel("Usuario de Consulta:")
        label_usuario.setFont(QFont("Segoe UI", 10, QFont.Weight.Bold))
        self.input_usuario = QLineEdit()
        self.input_usuario.setPlaceholderText("Ingrese usuario de informes")
        self.input_usuario.setMinimumHeight(44)
        self.input_usuario.setFont(QFont("Segoe UI", 10))
        self.input_usuario.returnPressed.connect(self.autenticar)
        layout.addWidget(label_usuario)
        layout.addWidget(self.input_usuario)
        
        # --- CAMPO DE CONTRASEÑA ---
        label_password = QLabel("Contraseña:")
        label_password.setFont(QFont("Segoe UI", 10, QFont.Weight.Bold))
        self.input_password = QLineEdit()
        self.input_password.setPlaceholderText("Ingrese contraseña de informes")
        self.input_password.setMinimumHeight(44)
        self.input_password.setFont(QFont("Segoe UI", 10))
        self.input_password.setEchoMode(QLineEdit.EchoMode.Password)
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
        btn_cancelar.clicked.connect(self.reject)
        layout_botones.addWidget(btn_cancelar)
        
        layout.addStretch()
        layout.addLayout(layout_botones)
        
        self.setLayout(layout)
        self.input_usuario.setFocus()
        
    def autenticar(self):
        """Valida las credenciales ingresadas contra la clave temporal requerida."""
        usuario = self.input_usuario.text().strip()
        password = self.input_password.text().strip()
        
        if not usuario or not password:
            QMessageBox.warning(self, "Error", "Complete todos los campos")
            return
            
        # Credenciales temporales requeridas por el cliente
        import os
        login_user = os.getenv("LOGIN_USER_REPORTES", "informe")
        login_pass = os.getenv("LOGIN_PASS_REPORTES", "informe123")
        if usuario == login_user and password == login_pass:
            QMessageBox.information(
                self, 
                "Bienvenido", 
                "Acceso concedido al Módulo de Informes SAP"
            )
            self.accept()
        else:
            QMessageBox.critical(self, "Error", "Usuario o contraseña de informes incorrectos")
            self.input_password.clear()
            self.input_usuario.setFocus()

def main():
    app = QApplication(sys.argv)
    
    try:
        logger.info("Iniciando Módulo de Consultas e Informes SAP...")
        login_window = LoginReportesWindow()
        
        if login_window.exec() == QDialog.DialogCode.Accepted:
            logger.info("Autenticación de informes exitosa. Lanzando ventana principal...")
            reportes_panel = ReportesMainWindow()
            reportes_panel.show()
            sys.exit(app.exec())
        else:
            logger.info("Inicio de sesión de informes cancelado por el usuario.")
            sys.exit(0)
            
    except Exception as e:
        logger.error(f"ERROR fatal en el módulo de informes: {str(e)}", exc_info=True)
        QMessageBox.critical(
            None, 
            "Error Fatal de Informes", 
            f"No se pudo iniciar el panel de informes:\n\n{str(e)}\n\n"
            "Verifique que el servicio de base de datos esté disponible."
        )
        sys.exit(1)

if __name__ == '__main__':
    main()
