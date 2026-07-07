import sys
import os
from datetime import datetime, date

# Ensure root path is imported
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from PyQt6.QtWidgets import QApplication
from FrontEnd.Teclado_new import TotemApp

# Create QAapp
app = QApplication(sys.argv)

# Mock datetime to control the date returned
class MockDate(date):
    @classmethod
    def today(cls):
        return cls(2026, 6, 10)

# Instantiate TotemApp
os.environ["QT_QPA_PLATFORM"] = "minimal"
window = TotemApp()

print("Initial date in app:", window.ultimo_dia_actualizacion)

# Simulate date change by modifying the variable and calling the method manually
print("Changing date and calling verificar_cambio_dia_manual...")
window.ultimo_dia_actualizacion = date(2026, 6, 9)  # Set last to yesterday
window.verificar_cambio_dia_manual()  # Call verification

print("Test complete.")
