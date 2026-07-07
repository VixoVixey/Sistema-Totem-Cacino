# -*- coding: utf-8 -*-
"""
ACTUALIZADOR UNIFICADO Y CONSOLIDADO DE MINUTAS
Ejecuta todo el pipeline (Word a Excel a Imagenes) de forma secuencial.
Diseñado para ser compilado en un solo ejecutable resguardando el código fuente.
"""
import sys
import os

# Asegurar ruta del proyecto
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from genMenuNormal.word_a_excel_completo import ejecutar as ejecutar_normal
from genMenuSandwich.word_a_excel_sandwich import ejecutar as ejecutar_sandwich
from GenImagen.genImagen import generar_imagenes

def main():
    print("=" * 70)
    print("  CASINO SALMONES ANTARTICA - PIPELINE DE ACTUALIZACION DE PANTALLAS")
    print("=" * 70)
    
    print("\n[1/3] Procesando Word de Minuta Normal a Excel...")
    ejecutar_normal()
    
    print("\n[2/3] Procesando Word de Minuta Sandwich a Excel...")
    ejecutar_sandwich()
    
    print("\n[3/3] Renderizando y actualizando las imagenes del Totem...")
    generar_imagenes('normal')
    generar_imagenes('sandwich')
    
    print("\n" + "=" * 70)
    print("  PROCESO COMPLETADO EXITOSAMENTE!")
    print("  Las pantallas del Totem han sido actualizadas con la minuta de hoy.")
    print("=" * 70)

if __name__ == "__main__":
    main()
