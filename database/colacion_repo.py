# -*- coding: utf-8 -*-
from sqlalchemy.orm import Session
from models.colacion import Colacion

class ColacionRepository:
    """
    Repositorio de Acceso a Datos para el modelo Colacion.
    
    Provee métodos estáticos para realizar el mantenimiento CRUD y consultas de selección
    del catálogo de menús de colación ("ALMUERZO", "CENA", etc.) y sus respectivos precios.
    """

    @staticmethod
    def obtener_por_codigo(db: Session, codigo_c: int) -> Colacion:
        """
        Recupera un servicio de colación por su código numérico primario (código de colación).
        
        Parámetros:
            db (Session): Sesión activa de SQLAlchemy.
            codigo_c (int): Identificador del registro a consultar.
            
        Retorna:
            Colacion: Instancia del modelo Colacion, o None si no existe.
        """
        return db.query(Colacion).filter(Colacion.codigo_c == codigo_c).first()

    @staticmethod
    def obtener_por_descripcion(db: Session, descripcion: str) -> Colacion:
        """
        Busca un servicio de colación activo coincidiendo exactamente por su descripción.
        
        Regla de Negocio (Integridad de Tótem):
            Este método es fundamental para el tótem de autoatención. Cuando el usuario presiona
            un botón de la pantalla (ej. "ALMUERZO"), el sistema utiliza este método para resolver
            el ID de la colación correspondiente en la base de datos para la posterior creación del vale.
            
        Parámetros:
            db (Session): Sesión activa de SQLAlchemy.
            descripcion (str): Nombre exacto del servicio a buscar (ej: "ALMUERZO CASINO").
            
        Retorna:
            Colacion: La colación activa encontrada, o None si no existe o está inactiva.
        """
        return db.query(Colacion).filter(
            Colacion.descripcion == descripcion,
            Colacion.estado == 1
        ).first()

    @staticmethod
    def crear_colacion(db: Session, descripcion: str, monto: int) -> Colacion:
        """
        Crea e inserta una nueva colación con su precio base.
        
        Parámetros:
            db (Session): Sesión de base de datos activa.
            descripcion (str): Nombre o descripción del servicio.
            monto (int): Valor unitario del plato/colación.
            
        Retorna:
            Colacion: Instancia de la colación persistida en la base de datos.
        """
        colacion = Colacion(
            descripcion=descripcion,
            monto=monto,
            estado=1
        )
        db.add(colacion)
        db.commit()
        db.refresh(colacion)
        return colacion

    @staticmethod
    def actualizar_colacion(db: Session, codigo_c: int, descripcion: str, monto: int, estado: int) -> Colacion:
        """
        Actualiza de forma completa los campos de un menú de colación existente.
        
        Parámetros:
            db (Session): Sesión activa de la base de datos.
            codigo_c (int): Identificador de la colación a actualizar.
            descripcion (str): Nueva descripción.
            monto (int): Nuevo monto asignado al plato.
            estado (int): Estado lógico del menú (1: Activo, 0: Inactivo).
            
        Retorna:
            Colacion: Instancia actualizada y refrescada, o None si el código no existía.
        """
        colacion = ColacionRepository.obtener_por_codigo(db, codigo_c)
        if not colacion:
            return None

        colacion.descripcion = descripcion
        colacion.monto = monto
        colacion.estado = estado

        db.commit()
        db.refresh(colacion)
        return colacion

    @staticmethod
    def cambiar_estado(db: Session, codigo_c: int, nuevo_estado: int) -> bool:
        """
        Activa o desactiva de forma lógica una colación en el casino.
        
        Al desactivar una colación, se oculta de las pantallas de selección del tótem
        pero permanece intacta en el historial para auditorías.
        
        Parámetros:
            db (Session): Sesión activa de la base de datos.
            codigo_c (int): ID de la colación.
            nuevo_estado (int): Estado de destino (1: Activo, 0: Inactivo).
            
        Retorna:
            bool: True si el cambio de estado fue exitoso, False si no se encontró.
        """
        col = ColacionRepository.obtener_por_codigo(db, codigo_c)
        if not col:
            return False
        col.estado = nuevo_estado
        db.commit()
        return True

    @staticmethod
    def listar_todas(db: Session):
        """
        Retorna el listado completo de colaciones ordenadas por su código primario.
        
        Parámetros:
            db (Session): Sesión de base de datos.
            
        Retorna:
            list[Colacion]: Colección de todas las colaciones.
        """
        return db.query(Colacion).order_by(Colacion.codigo_c).all()

    @staticmethod
    def listar_activas(db: Session):
        """
        Retorna únicamente los servicios de colaciones que están marcados como activos.
        
        Utilizado para listar y generar los botones dinámicos en la pantalla táctil
        del casino o el combo box de creación de vales manuales.
        
        Parámetros:
            db (Session): Sesión activa de SQLAlchemy.
            
        Retorna:
            list[Colacion]: Colección de colaciones activas en orden alfabético de descripción.
        """
        return db.query(Colacion).filter(Colacion.estado == 1).order_by(Colacion.descripcion).all()

