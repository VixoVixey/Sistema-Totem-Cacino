# -*- coding: utf-8 -*-
from sqlalchemy.orm import Session
from models.area import Area

class AreaRepository:
    """
    Repositorio de Acceso a Datos para el modelo Area.
    
    Implementa operaciones CRUD y filtros de búsqueda avanzada sobre la tabla 'area'.
    Es clave para gestionar la imputación de gastos contables a través del Centro de Costos SAP,
    el Centro de Beneficio (CEBE) y la cuenta de SAP.
    """

    @staticmethod
    def obtener_por_codigo(db: Session, codigo_a: int) -> Area:
        """
        Recupera un área específica mediante su código identificador primario.
        
        Parámetros:
            db (Session): Sesión activa de SQLAlchemy.
            codigo_a (int): Clave primaria del área a consultar.
            
        Retorna:
            Area: Instancia del modelo Area, o None si no existe en la base de datos.
        """
        return db.query(Area).filter(Area.codigo_a == codigo_a).first()

    @staticmethod
    def crear_area(db: Session, detalle: str, cuenta: int, centro: str, cebe: str, nombre: str) -> Area:
        """
        Crea e inserta un nuevo Centro de Costo (Área) configurando sus cuentas contables de SAP.
        
        Regla de Negocio:
            Al crearse un área nueva, su estado predeterminado es 1 (Activo), lo que permite
            asociarle trabajadores de manera inmediata.
            
        Parámetros:
            db (Session): Sesión activa de la base de datos.
            detalle (str): Descripción larga del área.
            cuenta (int): Código numérico de la Cuenta Contable de SAP.
            centro (str): Identificador del Centro de Costo de SAP.
            cebe (str): Centro de Beneficio (CEBE) asociado a SAP.
            nombre (str): Nombre amigable para mostrar en los listados e interfaz gráfica.
            
        Retorna:
            Area: La instancia de Area creada y persistida con su ID autoincremental asignado.
        """
        area = Area(
            detalle=detalle,
            cuenta=cuenta,
            centro=centro,
            cebe=cebe,
            nombre=nombre,
            estado=1
        )
        db.add(area)
        db.commit()
        db.refresh(area)
        return area

    @staticmethod
    def actualizar_area(db: Session, codigo_a: int, detalle: str, cuenta: int, centro: str, cebe: str, nombre: str, estado: int) -> Area:
        """
        Modifica todos los atributos de un área existente, incluyendo sus códigos de imputación SAP.
        
        Parámetros:
            db (Session): Sesión activa de la base de datos.
            codigo_a (int): Código del área a modificar.
            detalle (str): Nueva descripción.
            cuenta (int): Nueva cuenta contable.
            centro (str): Nuevo centro de costo.
            cebe (str): Nuevo centro de beneficio.
            nombre (str): Nuevo nombre amigable.
            estado (int): Estado lógico del área (1: Activo, 0: Inactivo).
            
        Retorna:
            Area: La instancia de Area actualizada y persistida, o None si no se encontró el código.
        """
        area = AreaRepository.obtener_por_codigo(db, codigo_a)
        if not area:
            return None

        area.detalle = detalle
        area.cuenta = cuenta
        area.centro = centro
        area.cebe = cebe
        area.nombre = nombre
        area.estado = estado

        db.commit()
        db.refresh(area)
        return area

    @staticmethod
    def cambiar_estado(db: Session, codigo_a: int, nuevo_estado: int) -> bool:
        """
        Cambia el estado lógico del área (Activa/Inactiva) sin borrar sus registros históricos.
        
        Útil para la desactivación lógica de áreas inactivas dentro de la organización.
        
        Parámetros:
            db (Session): Sesión de base de datos.
            codigo_a (int): Código del área.
            nuevo_estado (int): 1 para Activo, 0 para Inactivo.
            
        Retorna:
            bool: True si la operación fue exitosa, False si el área no existe.
        """
        area = AreaRepository.obtener_por_codigo(db, codigo_a)
        if not area:
            return False
        area.estado = nuevo_estado
        db.commit()
        return True

    @staticmethod
    def listar_todas(db: Session):
        """
        Retorna el listado completo de áreas, ordenadas ascendentemente por su código único.
        
        Parámetros:
            db (Session): Sesión activa de SQLAlchemy.
            
        Retorna:
            list[Area]: Colección de todas las áreas registradas en el sistema.
        """
        return db.query(Area).order_by(Area.codigo_a).all()

    @staticmethod
    def listar_activas(db: Session):
        """
        Retorna las áreas activas en el sistema, ordenadas por su nombre.
        
        Esencial para poblar combos de selección (QComboBox) en la interfaz gráfica
        evitando asociar consumos o trabajadores a áreas en desuso o inactivas.
        
        Parámetros:
            db (Session): Sesión activa de SQLAlchemy.
            
        Retorna:
            list[Area]: Colección de áreas activas listas para operaciones.
        """
        return db.query(Area).filter(Area.estado == 1).order_by(Area.nombre).all()

    @staticmethod
    def buscar_por_detalle(db: Session, query: str):
        """
        Realiza una búsqueda avanzada e insensible a mayúsculas/minúsculas (ilike) sobre múltiples columnas.
        
        Filtro de Texto:
            Busca coincidencias parciales del término ingresado en las columnas:
            - 'detalle' (ej. "operaciones")
            - 'nombre' (ej. "OPS")
            - 'centro' (ej. centro de costo SAP "CC-1002")
            
        Parámetros:
            db (Session): Sesión activa de SQLAlchemy.
            query (str): Término o subcadena de búsqueda.
            
        Retorna:
            list[Area]: Colección de áreas que coinciden con el término de búsqueda.
        """
        if not query:
            return AreaRepository.listar_todas(db)
        q = f"%{query}%"
        return db.query(Area).filter(
            (Area.detalle.ilike(q)) |
            (Area.nombre.ilike(q)) |
            (Area.centro.ilike(q))
        ).order_by(Area.codigo_a).all()

