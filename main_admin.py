# -*- coding: utf-8 -*-
"""
PUNTO DE ENTRADA EXCLUSIVO DEL SISTEMA ADMINISTRATIVO (OFFICE / FINANZAS & SAP)

Controla el acceso al panel gerencial del casino. Valida las credenciales
de seguridad mediante una ventana modal de Login antes de conceder privilegios
para cargar el panel central de administración y reportería para SAP.
"""
import sys
import os

# Agregar la ruta raíz del proyecto para resolver importaciones relativas sólidas
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from PyQt6.QtWidgets import QApplication, QMessageBox, QDialog
from FrontEnd.login_window import LoginWindow
from FrontEnd.admin_main_window import AdminMainWindow
from utils import get_logger

logger = get_logger(__name__)

def main():
    """
    Punto de entrada principal para el Panel de Administración Contable del Casino.
    
    Flujo de Control de Acceso:
        1. Inicializa la aplicación QT.
        2. Lanza de forma modal 'LoginWindow' bloqueando la pantalla principal.
        3. Si la base de datos valida las credenciales (hash bcrypt) y retorna 'Accepted':
           - Recupera la instancia del administrador autenticado.
           - Instancia y muestra 'AdminMainWindow', pasándole los datos de privilegios del usuario.
        4. Si el usuario cancela o cierra la ventana modal, aborta de manera limpia (exit 0).
        5. Cuenta con control global de excepciones críticas (PostgreSQL inalcanzable, etc.).
    """
    app = QApplication(sys.argv)
    
    try:
        logger.info("Iniciando aplicación de gestión administrativa (Filtro de Login)...")
        # Abre el modal de Login para proteger los datos financieros y de personal
        login_window = LoginWindow()
        
        # Ejecutar de manera modal el Login
        if login_window.exec() == QDialog.DialogCode.Accepted:
            admin_user = login_window.usuario_autenticado
            logger.info(f"Autenticación exitosa - Administrador activo: {admin_user.usuario}")
            
            # Lanzar el panel de administración central con los privilegios concedidos
            logger.info("Lanzando Panel de Administración Contable y SAP...")
            admin_panel = AdminMainWindow(admin_usuario=admin_user)
            admin_panel.show()
            
            # Comienza el bucle de eventos del panel principal
            sys.exit(app.exec())
        else:
            logger.info("Inicio de sesión cancelado o abortado por el usuario.")
            sys.exit(0)
            
    except Exception as e:
        logger.error(f"ERROR fatal en el módulo administrativo: {str(e)}", exc_info=True)
        # Cuadro de diálogo de error de contingencia
        QMessageBox.critical(
            None, 
            "Error Fatal de Administración", 
            f"No se pudo iniciar el panel de administración:\n\n{str(e)}\n\n"
            "Verifique que el servicio PostgreSQL de Salmones Antártica esté activo."
        )
        sys.exit(1)

if __name__ == '__main__':
    main()

