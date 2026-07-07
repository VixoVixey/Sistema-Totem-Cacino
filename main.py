# -*- coding: utf-8 -*-
"""
PUNTO DE ENTRADA DEL SISTEMA - TÓTEM DE AUTOSERVICIO (KIOSKO)

Maneja la inicialización de la interfaz de usuario para el autoservicio de casino,
configura el control global de excepciones no controladas y registra en bitácoras
el estado de arranque de la aplicación.
"""
import sys
import os

# Agregar la ruta base del proyecto para permitir importaciones relativas sólidas
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from PyQt6.QtWidgets import QApplication, QMessageBox
from FrontEnd.Teclado_new import TotemApp
from utils import get_logger

logger = get_logger(__name__)

def main():
    """
    Punto de entrada principal para el Tótem Kiosko del Casino.
    
    Lógica de Arranque:
        1. Crea e inicializa el bucle de eventos principal mediante QApplication.
        2. Instancia la ventana interactiva TotemApp.
        3. Muestra la interfaz táctil en modo maximizado o según configuración.
        4. Cuenta con un bloque Try/Catch global para capturar errores de base de datos
           (PostgreSQL caída, tablas inexistentes) y mostrar advertencias amigables al usuario.
    """
    app = QApplication(sys.argv)
    
    try:
        logger.info("Iniciando Tótem de Autoservicio del Casino Salmones Antártica...")
        # Instancia la aplicación interactiva del Totem (Teclado_new)
        totem = TotemApp()
        totem.show()
        
        # Ejecuta el bucle de eventos de la aplicación PyQt6
        sys.exit(app.exec())
    
    except Exception as e:
        logger.error(f"ERROR fatal en el arranque del Tótem: {str(e)}", exc_info=True)
        # Diálogo emergente crítico en caso de falla de base de datos o dependencias
        QMessageBox.critical(
            None, 
            "Error Fatal de Inicialización", 
            f"No se pudo iniciar el Totem de Autoservicio:\n\n{str(e)}\n\n"
            "Verifique que el servicio PostgreSQL esté activo e init_db.py haya sido ejecutado exitosamente."
        )
        sys.exit(1)

if __name__ == '__main__':
    main()

