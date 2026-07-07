# -*- coding: utf-8 -*-
"""
EJECUTOR CANONICAL DE PRUEBAS AUTOMATIZADAS
Ejecuta la suite completa de pytest (unitarias, integración y UI) usando Qt Headless.
Compatible con codificación de consola de Windows (sin emojis).
"""
import sys
import os
import pytest

def ejecutar_pruebas():
    print("=" * 70)
    print("  EJECUTOR DE PRUEBAS FUNCIONALES AUTOMATIZADAS - CASINO SALMONES")
    print("=" * 70)
    print("Inicializando suite con dependencias: pytest + pytest-qt + Qt Headless...\n")

    # Forzar plataforma minimal headless de Qt para que los tests gráficos se ejecuten
    # de forma ultra rápida en el background sin abrir ventanas físicas en la pantalla.
    os.environ["QT_QPA_PLATFORM"] = "minimal"

    # Ejecutar pytest pasándole la ruta de la carpeta de pruebas y verbosidad
    args = ["-v", "tests/"]
    exit_code = pytest.main(args)

    print("\n" + "=" * 70)
    if exit_code == 0:
        print("  RESULTADO FINAL: TODAS LAS PRUEBAS PASARON EXITOSAMENTE! (100% OK)")
        print("  El sistema es robusto, libre de regresiones y listo para produccion.")
    else:
        print("  RESULTADO FINAL: ALGUNAS PRUEBAS FALLARON. [Error]")
        print("  Por favor, verifique el log detallado superior para diagnosticar.")
    print("=" * 70)

    sys.exit(exit_code)

if __name__ == "__main__":
    ejecutar_pruebas()
