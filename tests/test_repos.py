# -*- coding: utf-8 -*-
import pytest
from datetime import datetime, timedelta
from database.trabajador_repo import TrabajadorRepository
from database.area_repo import AreaRepository
from database.colacion_repo import ColacionRepository
from database.vale_repo import ValeRepository

from models.trabajador import Trabajador
from models.area import Area
from models.colacion import Colacion
from models.pertenece import Pertenece
from models.tiene import Tiene

def test_trabajador_repository_crud(db):
    """Prueba que el CRUD de Trabajador funcione perfectamente en la base de datos"""
    # 1. Crear área de prueba
    area = Area(detalle="Planta de Proceso Test", cuenta=512010, centro="TS001", cebe="CE001", nombre="PLANTA TEST", estado=1)
    db.add(area)
    db.flush()
    
    # 2. Registrar trabajador (Usamos un RUT de prueba no existente en la semilla)
    rut = "24.567.890-8"
    nombres = "Vicente Ignacio"
    ap_p = "Munoz"
    ap_m = "Munoz"
    
    TrabajadorRepository.crear_trabajador(db, rut, nombres, ap_p, ap_m, area.codigo_a)
    
    # 3. Obtener y verificar
    trabajador = TrabajadorRepository.obtener_por_rut(db, rut)
    assert trabajador is not None
    assert trabajador.nombres == nombres
    assert trabajador.apellido_p == ap_p
    
    # 4. Modificar trabajador
    TrabajadorRepository.actualizar_trabajador(db, rut, "Vicente Modificado", ap_p, ap_m, area.codigo_a, estado=1)
    db.refresh(trabajador)
    assert trabajador.nombres == "Vicente Modificado"
    
    # 5. Desactivar trabajador
    TrabajadorRepository.desactivar_trabajador(db, rut)
    db.refresh(trabajador)
    assert trabajador.estado == 0

def test_vale_repository_bloqueo_diario(db):
    """Prueba la regla de negocio crítica: Un almuerzo al día por trabajador"""
    # 1. Crear entorno: Area, Colacion y Trabajador
    area = Area(detalle="Casino Test", cuenta=512020, centro="TS002", cebe="CE002", nombre="TEST CASINO", estado=1)
    db.add(area)
    colacion = Colacion(descripcion="ALMUERZO TEST", monto=4500, estado=1)
    db.add(colacion)
    db.flush()
    
    # Usar RUT de test único que no colisione con la semilla
    rut = "22.345.678-2"
    TrabajadorRepository.crear_trabajador(db, rut, "Juan", "Perez", "Munoz", area.codigo_a)
    
    # 2. Inicialmente no debe tener vales hoy
    assert ValeRepository.trabajador_tiene_vale_hoy(db, rut) is False
    
    # 3. Registrar el primer vale (Debe ser exitoso)
    vale = ValeRepository.registrar_vale(db, rut, colacion.codigo_c, area.codigo_a)
    assert vale is not None
    assert vale.rut == rut
    
    # 4. Comprobar nuevamente (Debe salir True, indicando que ya tiene vale hoy)
    assert ValeRepository.trabajador_tiene_vale_hoy(db, rut) is True

def test_obtener_reporte_sap_agrupado(db):
    """Prueba que el reporte consolidado SAP agrupe y sume montos contables correctamente"""
    # 1. Crear datos
    area = Area(detalle="Finanzas Test", cuenta=512030, centro="TS003", cebe="CE003", nombre="FINANZAS TEST", estado=1)
    db.add(area)
    colacion = Colacion(descripcion="ALMUERZO SAP", monto=5000, estado=1)
    db.add(colacion)
    db.flush()
    
    # Usar dos RUTs de test únicos que no colisionen con la semilla
    rut1 = "22.345.678-2"
    rut2 = "23.456.789-6"
    TrabajadorRepository.crear_trabajador(db, rut1, "Juan", "Perez", "Munoz", area.codigo_a)
    TrabajadorRepository.crear_trabajador(db, rut2, "Maria", "Gonzalez", "Tapia", area.codigo_a)
    
    # Registrar un vale para cada trabajador
    ValeRepository.registrar_vale(db, rut1, colacion.codigo_c, area.codigo_a)
    ValeRepository.registrar_vale(db, rut2, colacion.codigo_c, area.codigo_a)
    
    # 2. Generar el reporte
    hoy = datetime.now()
    reporte = ValeRepository.obtener_reporte_sap(db, hoy, hoy, colacion.codigo_c)
    
    # 3. Verificar agregación contable: 2 vales de $5000 = $10000 total
    assert len(reporte) >= 1
    row = [r for r in reporte if r.codigo_a == area.codigo_a][0]
    assert row.cantidad_vales == 2
    assert row.costo_total == 10000
    assert row.cuenta == 512030
    assert row.centro == "TS003"
    assert row.cebe == "CE003"
