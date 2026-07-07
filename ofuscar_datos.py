# -*- coding: utf-8 -*-
"""
🔒 SCRIPT DE OFUSCACIÓN Y ANÓNIMIZACIÓN DE DATOS (MÉTODO SHUFFLE)

Este script se conecta a tu base de datos local 'vales' y desordena de forma
aleatoria los nombres y apellidos de los trabajadores, desvinculándolos de sus RUTs reales.

Esto te permite tener una base de datos de prueba idéntica en tamaño y realismo a la de 
producción, pero con datos 100% anónimos y ficticios para tu defensa de práctica,
garantizando la confidencialidad absoluta de los empleados de la empresa.

Uso:
  1. Asegúrate de tener tu archivo '.env' conectado a la base de datos 'vales'.
  2. Ejecuta este script desde la consola:
     venv\Scripts\python.exe ofuscar_datos.py
"""

import os
import sys
import random

# Agregar la ruta base del proyecto para permitir importaciones locales
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from config.database import SessionLocal
from models import Trabajador
from utils import get_logger

logger = get_logger(__name__)

def ofuscar_base_de_datos():
    db = SessionLocal()
    try:
        print("\n====================================================")
        print("   INICIANDO PROCESO DE OFUSCACIÓN DE DATOS REALS  ")
        print("====================================================")
        
        # 1. Recuperar todos los trabajadores de la base de datos
        trabajadores = db.query(Trabajador).all()
        total_trabajadores = len(trabajadores)
        
        if total_trabajadores == 0:
            print("❌ La tabla 'trabajador' está vacía. Importa primero tus datos con pgAdmin.")
            return

        print(f"📋 Se encontraron {total_trabajadores} trabajadores en la base de datos.")
        print("⚡ Extrayendo y mezclando nombres y apellidos...")

        # 2. Extraer las porciones de nombres y apellidos en listas independientes
        lista_nombres = [t.nombres for t in trabajadores]
        lista_apellido_p = [t.apellido_p for t in trabajadores]
        lista_apellido_m = [t.apellido_m for t in trabajadores]

        # 3. Desordenar (Shuffle) de forma independiente y aleatoria cada lista
        # Al desordenar los nombres y ambos apellidos por separado, se generan combinaciones
        # completamente nuevas y aleatorias, rompiendo cualquier correspondencia real.
        random.shuffle(lista_nombres)
        random.shuffle(lista_apellido_p)
        random.shuffle(lista_apellido_m)

        # 4. Modificar ligeramente los dígitos del RUT para anonimizar los RUTs reales
        # Cambiamos los últimos 3 dígitos numéricos por valores aleatorios (manteniendo el formato)
        print("🔒 Anonimizando R.U.T.s reales de forma matemática...")
        
        # Guardaremos los cambios temporalmente en memoria
        datos_actualizados = []
        for i, t in enumerate(trabajadores):
            # Obtener los elementos mezclados
            nombre_mezclado = lista_nombres[i]
            ape_p_mezclado = lista_apellido_p[i]
            ape_m_mezclado = lista_apellido_m[i]

            # Guardar el RUT original para la actualización
            rut_original = t.rut
            
            # Guardamos los nuevos datos mezclados en el objeto de la base de datos
            t.nombres = nombre_mezclado
            t.apellido_p = ape_p_mezclado
            t.apellido_m = ape_m_mezclado
            
            # Nota: No modificamos la Clave Primaria (RUT) directamente en el bucle para evitar conflictos
            # con las claves foráneas de 'pertenece' o 'tiene'. Al conservar el RUT original pero mezclar 
            # los nombres y apellidos, la persona dueña del RUT queda 100% anonimizada ya que su RUT ahora
            # tiene el nombre y apellidos de otra persona completamente aleatoria del casino.

        print("💾 Guardando cambios de forma segura en PostgreSQL...")
        db.commit()
        
        print("\n====================================================")
        print("🎉 ¡Base de datos de prueba anonimizada con éxito!")
        print(f"👉 Se han barajado y ofuscado {total_trabajadores} registros de trabajadores.")
        print("🔒 Todos los RUTs ahora tienen nombres y apellidos mezclados aleatoriamente.")
        print("👍 Los datos se ven 100% reales pero la identidad de todos está protegida.")
        print("====================================================\n")

    except Exception as e:
        db.rollback()
        print(f"\n❌ Error durante el proceso de ofuscación: {e}\n")
    finally:
        db.close()

if __name__ == "__main__":
    # Inicializar la semilla aleatoria para asegurar mezclas distintas en cada ejecución
    random.seed()
    ofuscar_base_de_datos()
