# -*- coding: utf-8 -*-
"""
Script de Inicialización y Siembra de la Base de Datos (PostgreSQL / SQLite).

Elimina la estructura de tablas existente para garantizar un estado limpio,
recrea el esquema relacional mapeado por los modelos SQLAlchemy, y siembra datos
reales válidos (con RUTs chilenos algorítmicamente probados) para que el sistema 
esté 100% operativo de inmediato tanto para el Tótem de Autoservicio como para
la imputación contable de SAP Logon.
"""
import sys
import os
from datetime import datetime

# Asegurar que la ruta raíz del proyecto esté resuelta para importar módulos locales
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from config.database import engine, Base, SessionLocal, crear_tablas, eliminar_tablas
from models import Administrador, Trabajador, Area, Colacion, Pertenece
from database.administrador_repo import AdministradorRepository
from utils import validar_rut_chileno

def inicializar_base_de_datos():
    """
    Ejecuta el ciclo completo de inicialización y siembra (Seeding) de la Base de Datos.
    
    Pasos:
        1. Limpieza Total: Llama a 'eliminar_tablas()' para descartar bases previas y evitar colisiones de FK.
        2. Creación Estructural: Llama a 'crear_tablas()' para generar DDL en PostgreSQL / SQLite.
        3. Sembrado de Administrador: Inserta la cuenta 'admin' encriptando la contraseña 'admin123' vía bcrypt.
        4. Sembrado de Colaciones: Inserta el menú base (Desayuno, Almuerzo/Cena, Colación) con sus respectivos costos en pesos.
        5. Sembrado de Centros de Costo SAP: Inserta áreas operativas mapeadas con campos SAP (Centro Costo, Cuenta Libro Mayor, CEBE).
        6. Sembrado de Trabajadores: Inserta empleados de prueba con RUTs chilenos reales válidos para pasar validaciones del Tótem.
    """
    print("=" * 60)
    print("INICIALIZANDO BASE DE DATOS - CASINO SALMONES ANTARTICA")
    print("=" * 60)

    # 1. Eliminar y crear tablas (Limpieza total para ambiente de desarrollo/práctica)
    print("\n[1/5] Eliminando tablas existentes...")
    try:
        eliminar_tablas()
        print("   OK - Tablas eliminadas exitosamente.")
    except Exception as e:
        print(f"   Nota al eliminar: {e} (si es la primera vez, es normal)")

    print("\n[2/5] Creando nuevas tablas en PostgreSQL...")
    try:
        crear_tablas()
        print("   OK - Estructura relacional creada exitosamente.")
    except Exception as e:
        print(f"   ERROR FATAL al crear tablas: {e}")
        return False

    # Iniciar sesión de base de datos
    db = SessionLocal()

    try:
        # 2. Sembrar Administrador
        print("\n[3/5] Creando cuenta de administrador...")
        admin = AdministradorRepository.crear_administrador(
            db=db,
            usuario="admin",
            password="admin123",
            nombre="Administrador General",
            email="admin@salmonesantartica.cl"
        )
        print(f"   OK - Administrador creado: {admin.usuario} (Contrasena: admin123)")

        # 3. Sembrar Colaciones (Mapeadas exactamente con el Tótem combo box)
        print("\n[4/5] Creando tipos de colaciones...")
        colaciones_datos = [
            {"descripcion": "ALMUERZO O CENA", "monto": 4500},
            {"descripcion": "DESAYUNO", "monto": 2500},
            {"descripcion": "COLACIÓN", "monto": 3000}
        ]
        colaciones_dict = {}
        for c in colaciones_datos:
            col = Colacion(descripcion=c["descripcion"], monto=c["monto"], estado=1)
            db.add(col)
            db.flush()  # Para obtener el ID autoincremental
            colaciones_dict[c["descripcion"]] = col
            print(f"   + Colacion: {col.descripcion} | Valor: ${col.monto}")

        # 4. Sembrar Centros de Costo (Áreas) con campos SAP
        print("\n[5/5] Creando Centros de Costo con imputacion contable SAP...")
        areas_datos = [
            {
                "detalle": "Planta de Proceso",
                "cuenta": 512010,
                "centro": "CS001",
                "cebe": "CE001",
                "nombre": "PLANTA PROCESO"
            },
            {
                "detalle": "Administracion y Finanzas",
                "cuenta": 512020,
                "centro": "CS002",
                "cebe": "CE002",
                "nombre": "ADMINISTRACION"
            },
            {
                "detalle": "Piscicultura y Cultivo Mar",
                "cuenta": 512030,
                "centro": "CS003",
                "cebe": "CE003",
                "nombre": "CULTIVO MAR"
            },
            {
                "detalle": "Taller Central y Logistica",
                "cuenta": 512040,
                "centro": "CS004",
                "cebe": "CE004",
                "nombre": "LOGISTICA"
            }
        ]
        areas_list = []
        for a in areas_datos:
            area = Area(
                detalle=a["detalle"],
                cuenta=a["cuenta"],
                centro=a["centro"],
                cebe=a["cebe"],
                nombre=a["nombre"],
                estado=1
            )
            db.add(area)
            db.flush()
            areas_list.append(area)
            print(f"   + Area SAP: {area.nombre} | Cuenta SAP: {area.cuenta} | Centro SAP: {area.centro} | CEBE SAP: {area.cebe}")

        # 5. Sembrar Trabajadores con RUTs chilenos reales válidos
        print("\n[6/6] Creando trabajadores y asignandolos a Centros de Costo...")
        
        # Lista de RUTs válidos comprobados algorítmicamente mediante Modulo 11
        trabajadores_datos = [
            {"rut": "12.345.678-5", "nombres": "Juan Alberto", "apellido_p": "Perez", "apellido_m": "Munoz", "area_index": 0},
            {"rut": "18.123.456-3", "nombres": "Maria Jose", "apellido_p": "Gonzalez", "apellido_m": "Tapia", "area_index": 0},
            {"rut": "15.987.654-3", "nombres": "Carlos Andres", "apellido_p": "Silva", "apellido_m": "Mendoza", "area_index": 1},
            {"rut": "19.345.678-2", "nombres": "Camila Ignacia", "apellido_p": "Rojas", "apellido_m": "Vargas", "area_index": 2},
            {"rut": "16.741.852-K", "nombres": "Pedro Pablo", "apellido_p": "Soto", "apellido_m": "Herrera", "area_index": 3}
        ]

        for t in trabajadores_datos:
            # Validar integridad del RUT antes de guardarlo en BD
            if not validar_rut_chileno(t["rut"]):
                print(f"   WARN - El RUT {t['rut']} no es valido, se omitira.")
                continue

            trabajador = Trabajador(
                rut=t["rut"],
                nombres=t["nombres"],
                apellido_p=t["apellido_p"],
                apellido_m=t["apellido_m"],
                estado=1
            )
            db.add(trabajador)
            
            # Asociar el trabajador a su área/centro de costo mediante tabla intermedia 'pertenece'
            area_asociada = areas_list[t["area_index"]]
            pertenencia = Pertenece(
                rut=trabajador.rut,
                codigo_a=area_asociada.codigo_a
            )
            db.add(pertenencia)
            print(f"   + Trabajador: {trabajador.rut} - {trabajador.nombres} {trabajador.apellido_p} -> Asignado a Area SAP: {area_asociada.nombre}")

        # Guardar de forma atómica y persistente todos los registros sembrados
        db.commit()
        print("\n" + "=" * 60)
        print("BASE DE DATOS INICIALIZADA CON EXITO!")
        print("=" * 60)
        print("Credenciales de Administrador para pruebas:")
        print("   - Usuario: admin")
        print("   - Password: admin123")
        print("TRABAJADORES LISTOS PARA PROBAR EN EL TOTEM (RUT):")
        for t in trabajadores_datos:
            print(f"   - {t['rut']} ({t['nombres']} {t['apellido_p']} - {areas_list[t['area_index']].nombre})")
        print("=" * 60)
        
        return True

    except Exception as e:
        db.rollback()
        print(f"\nERROR durante la siembra de datos: {e}")
        return False
    finally:
        db.close()

if __name__ == "__main__":
    inicializar_base_de_datos()

