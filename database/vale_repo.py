# -*- coding: utf-8 -*-
from sqlalchemy.orm import Session
from sqlalchemy import func
from datetime import datetime, time
from models.tiene import Tiene
from models.area import Area
from models.colacion import Colacion
from models.trabajador import Trabajador

class ValeRepository:
    """
    Repositorio de Acceso a Datos para el modelo Tiene (Vales/Tickets).
    
    Este repositorio coordina la emisión de vales de colación del casino corporativo.
    Implementa reglas de negocio críticas, como la prevención de fraudes o consumos duplicados
    (límite de 1 vale diario por trabajador), y genera reportes consolidados agrupados por
    Centros de Costo listos para ser exportados o cargados de forma directa en SAP.
    """

    @staticmethod
    def registrar_vale(db: Session, rut: str, codigo_c: int, codigo_a: int) -> Tiene:
        """
        Emite físicamente un nuevo vale de consumo de colación en la base de datos.
        
        Parámetros:
            db (Session): Sesión activa de SQLAlchemy para coordinar la transacción.
            rut (str): RUT del trabajador que retira la colación.
            codigo_c (int): Identificador de la colación seleccionada (ej. Almuerzo).
            codigo_a (int): Área/Centro de Costo al cual se le cargará contablemente el consumo.
            
        Retorna:
            Tiene: La instancia de la transacción 'Tiene' guardada y confirmada en base de datos.
        """
        colacion = db.query(Colacion).filter(Colacion.codigo_c == codigo_c).first()
        valor_colacion = colacion.monto if colacion else 0

        vale = Tiene(
            rut=rut,
            codigo_c=codigo_c,
            codigo_a=codigo_a,
            fecha=datetime.now(),  # Registra la estampa de tiempo exacta de impresión del ticket
            valor=valor_colacion
        )
        db.add(vale)
        db.commit()
        db.refresh(vale)
        return vale

    @staticmethod
    def trabajador_tiene_vale_hoy(db: Session, rut: str) -> bool:
        """
        Aplica la Regla de Negocio Crítica: Límite de Consumo Diario.
        
        Regla de Negocio:
            Cada trabajador tiene permitido retirar un máximo de UN (1) vale de consumo al día.
            Esto evita duplicación de cobros, fraudes o que un empleado retire vales adicionales
            para terceros.
            
        Implementación Técnica:
            Para asegurar la validación, se calcula dinámicamente el inicio absoluto del día actual (00:00:00.000000)
            y el final absoluto del día actual (23:59:59.999999) mediante 'datetime.combine' y los límites
            time.min y time.max.
            Luego, se realiza una consulta rápida que determina si ya existe algún ticket registrado
            para dicho RUT en ese rango de tiempo.
            
        Parámetros:
            db (Session): Sesión activa de la base de datos.
            rut (str): RUT del trabajador a auditar.
            
        Retorna:
            bool: True si el trabajador ya registra un vale el día de hoy; False en caso contrario.
        """
        hoy_inicio = datetime.combine(datetime.now().date(), time.min)
        hoy_fin = datetime.combine(datetime.now().date(), time.max)
        
        # Filtra registros del día de hoy para el RUT indicado de manera robusta
        cleaned_rut = rut.replace(".", "").replace("-", "").replace(" ", "").upper()
        existe = db.query(Tiene).filter(
            func.replace(func.replace(func.replace(Tiene.rut, '.', ''), '-', ''), ' ', '').ilike(cleaned_rut),
            Tiene.fecha >= hoy_inicio,
            Tiene.fecha <= hoy_fin
        ).first()
        
        return existe is not None

    @staticmethod
    def obtener_reporte_sap(db: Session, fecha_inicio: datetime, fecha_fin: datetime, codigo_c: int = None):
        """
        Genera el informe consolidado por Centro de Costo (Área) estructurado para importación contable en SAP.
        
        Lógica del Reporte (Agrupación y Agregación SQL):
            1. Une (JOIN) la tabla 'Area' con las transacciones 'Tiene' (vales) mediante la clave de imputación.
            2. Une (JOIN) la tabla transaccional con 'Colacion' para obtener los precios individuales consumidos.
            3. Filtra la información considerando el rango completo de fechas de inicio (00:00:00) a fin (23:59:59).
            4. Si se provee una colación específica (ej. solo vales de "CENA"), filtra de forma selectiva por esa colación.
            5. Agrupa los resultados (GROUP BY) por cada una de las columnas contables que requiere SAP:
               - código del área, descripción, cuenta contable de SAP, centro de costo SAP y centro de beneficio SAP (CEBE).
            6. Calcula agregados aritméticos:
               - 'cantidad_vales': Mediante 'func.count' cuenta el total de transacciones por área.
               - 'costo_total': Mediante 'func.sum' totaliza el costo monetario imputado a cada Centro de Costo.
               
        Parámetros:
            db (Session): Sesión activa de la base de datos.
            fecha_inicio (datetime): Límite inferior del rango de fechas.
            fecha_fin (datetime): Límite superior del rango de fechas.
            codigo_c (int, opcional): Filtrar opcionalmente por un tipo específico de colación.
            
        Retorna:
            list[Row]: Lista de filas con el consolidado por área contable, cantidades y costos totales.
        """
        # Estandarizar rango de fechas para cubrir el día completo de inicio y fin
        rango_inicio = datetime.combine(fecha_inicio.date() if hasattr(fecha_inicio, 'date') else fecha_inicio, time.min)
        rango_fin = datetime.combine(fecha_fin.date() if hasattr(fecha_fin, 'date') else fecha_fin, time.max)

        # Construcción de la consulta avanzada con agregación ORM
        query = db.query(
            Area.codigo_a,
            Area.detalle,
            Area.cuenta,
            Area.centro,
            Area.cebe,
            Area.nombre.label('nombre_area'),
            func.count(Tiene.codigo_t).label('cantidad_vales'),
            func.sum(Colacion.monto).label('costo_total')
        ).\
        join(Tiene, Area.codigo_a == Tiene.codigo_a).\
        join(Colacion, Tiene.codigo_c == Colacion.codigo_c).\
        filter(Tiene.fecha >= rango_inicio, Tiene.fecha <= rango_fin)

        # Filtro condicional por tipo de colación
        if codigo_c is not None:
            query = query.filter(Tiene.codigo_c == codigo_c)

        # Agrupación y ordenación final por criterios SAP y nombre amigable de área
        reporte = query.group_by(
            Area.codigo_a,
            Area.detalle,
            Area.cuenta,
            Area.centro,
            Area.cebe,
            Area.nombre
        ).order_by(Area.nombre).all()

        return reporte

