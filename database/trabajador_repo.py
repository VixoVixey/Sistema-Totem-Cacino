# -*- coding: utf-8 -*-
from sqlalchemy.orm import Session
from models.trabajador import Trabajador
from models.pertenece import Pertenece
from models.area import Area

class TrabajadorRepository:
    """
    Repositorio de Acceso a Datos para el modelo Trabajador.
    
    Encapsula toda la lógica de consultas complejas de base de datos relacionales, 
    incluyendo cruces de tablas (JOINS) con las entidades 'Area' y 'Pertenece' para 
    recuperar la imputación contable de cada trabajador en un único llamado.
    """

    @staticmethod
    def obtener_por_rut(db: Session, rut: str) -> Trabajador:
        """
        Busca y retorna un trabajador específico según su RUT.
        
        Parámetros:
            db (Session): Sesión activa de SQLAlchemy.
            rut (str): RUT único del trabajador a consultar.
            
        Retorna:
            Trabajador: Instancia de Trabajador encontrada, o None si no existe.
        """
        from sqlalchemy import func
        cleaned_rut = rut.replace(".", "").replace("-", "").replace(" ", "").upper()
        return db.query(Trabajador).filter(
            func.replace(func.replace(func.replace(Trabajador.rut, '.', ''), '-', ''), ' ', '').ilike(cleaned_rut)
        ).order_by(Trabajador.estado.desc()).first()

    @staticmethod
    def obtener_con_area(db: Session, rut: str):
        """
        Obtiene un trabajador junto con su Área y Centro de Costo (SAP) asociado mediante un INNER JOIN.
        
        Consulta SQL equivalente:
            SELECT t.*, a.* FROM trabajador t
            INNER JOIN pertenece p ON t.rut = p.rut
            INNER JOIN area a ON p.codigo_a = a.codigo_a
            WHERE t.rut = :rut LIMIT 1;
            
        Regla de Negocio (Validación del Tótem):
            Este método es fundamental para el tótem de autoatención. Cuando un trabajador digita 
            su RUT en la pantalla, el sistema verifica mediante este INNER JOIN que el trabajador no solo exista, 
            sino que tenga un área de cargo contable asignada para poder imputar el costo de la colación.
            
        Parámetros:
            db (Session): Sesión activa de la base de datos.
            rut (str): RUT del trabajador a buscar.
            
        Retorna:
            tuple[Trabajador, Area]: Tupla con los objetos instanciados, o (None, None) si no se encuentra.
        """
        from sqlalchemy import func
        cleaned_rut = rut.replace(".", "").replace("-", "").replace(" ", "").upper()
        result = db.query(Trabajador, Area).\
            join(Pertenece, Trabajador.rut == Pertenece.rut).\
            join(Area, Pertenece.codigo_a == Area.codigo_a).\
            filter(
                func.replace(func.replace(func.replace(Trabajador.rut, '.', ''), '-', ''), ' ', '').ilike(cleaned_rut)
            ).order_by(Trabajador.estado.desc()).first()
        return result if result else (None, None)

    @staticmethod
    def crear_trabajador(db: Session, rut: str, nombres: str, apellido_p: str, apellido_m: str, codigo_a: int) -> Trabajador:
        """
        Registra un trabajador en el sistema y le asocia inmediatamente su área contable inicial.
        
        Manejo Transaccional Atómico:
            Este método inserta registros en dos tablas distintas ('trabajador' y 'pertenece') 
            como parte de una única transacción. 
            1. Se agrega el objeto Trabajador a la sesión.
            2. Se ejecuta 'db.flush()' para enviar el trabajador a la base de datos de manera temporal, 
               validando restricciones de clave primaria sin confirmar la transacción aún.
            3. Se crea y agrega la asociación Pertenece.
            4. Se confirma la transacción completa con 'db.commit()'. Si alguna inserción falla, 
               se puede revertir completamente evitando estados inconsistentes (huérfanos).
               
        Parámetros:
            db (Session): Sesión activa de la base de datos.
            rut (str): RUT único del trabajador.
            nombres (str): Nombres del trabajador.
            apellido_p (str): Apellido paterno.
            apellido_m (str): Apellido materno.
            codigo_a (int): Código identificador del área a asociar.
            
        Retorna:
            Trabajador: La instancia de Trabajador creada y confirmada.
        """
        trabajador = Trabajador(
            rut=rut,
            nombres=nombres,
            apellido_p=apellido_p,
            apellido_m=apellido_m,
            estado=1
        )
        db.add(trabajador)
        db.flush()  # Envía la sentencia de inserción al motor para asegurar el rut antes de crear pertenencia

        pertenece = Pertenece(
            rut=rut,
            codigo_a=codigo_a
        )
        db.add(pertenece)
        db.commit()  # Confirma ambas operaciones atómicamente
        db.refresh(trabajador)
        return trabajador

    @staticmethod
    def actualizar_trabajador(db: Session, rut: str, nombres: str, apellido_p: str, apellido_m: str, codigo_a: int, estado: int) -> Trabajador:
        """
        Actualiza los datos personales, estado y área contable asociada a un trabajador.
        
        Lógica:
            Busca al trabajador. Si existe, actualiza sus campos de texto. Luego, consulta
            la pertenencia activa en la tabla 'pertenece' para redirigir la relación al nuevo 'codigo_a'.
            Si no existiera un registro de pertenencia previo, lo crea.
            
        Parámetros:
            db (Session): Sesión activa de la base de datos.
            rut (str): RUT del trabajador a actualizar.
            nombres (str): Nuevos nombres.
            apellido_p (str): Nuevo apellido paterno.
            apellido_m (str): Nuevo apellido materno.
            codigo_a (int): Nuevo código de área contable SAP.
            estado (int): Nuevo estado de habilitación (1: Activo, 0: Inactivo).
            
        Retorna:
            Trabajador: Instancia del trabajador actualizada, o None si no se encuentra.
        """
        trabajador = TrabajadorRepository.obtener_por_rut(db, rut)
        if not trabajador:
            return None

        trabajador.nombres = nombres
        trabajador.apellido_p = apellido_p
        trabajador.apellido_m = apellido_m
        trabajador.estado = estado

        # Buscar y actualizar su área contable asignada en la tabla intermedia
        pertenencia = db.query(Pertenece).filter(Pertenece.rut == rut).first()
        if pertenencia:
            pertenencia.codigo_a = codigo_a
        else:
            # Mecanismo de contingencia por si el trabajador se registró inicialmente sin área
            nueva_pertenencia = Pertenece(rut=rut, codigo_a=codigo_a)
            db.add(nueva_pertenencia)

        db.commit()
        db.refresh(trabajador)
        return trabajador

    @staticmethod
    def desactivar_trabajador(db: Session, rut: str) -> bool:
        """
        Deshabilita de forma lógica (Soft Delete) el acceso de un trabajador al casino.
        
        Regla de Negocio (Bloqueo de Consumo):
            Al establecer el estado del trabajador a 0 (Inactivo), la interfaz del tótem 
            rechazará cualquier intento de generación de vales, mostrando un mensaje de advertencia.
            Sin embargo, se conservan los datos y vales históricos asociados al RUT para efectos 
            de auditorías contables de meses anteriores.
            
        Parámetros:
            db (Session): Sesión activa de la base de datos.
            rut (str): RUT del trabajador a desactivar.
            
        Retorna:
            bool: True si la desactivación fue exitosa, False si no existe el RUT.
        """
        trabajador = TrabajadorRepository.obtener_por_rut(db, rut)
        if not trabajador:
            return False
        trabajador.estado = 0
        db.commit()
        return True

    @staticmethod
    def activar_trabajador(db: Session, rut: str) -> bool:
        """
        Habilita nuevamente a un trabajador inactivo en la base de datos.
        
        Permite restaurar de forma inmediata el acceso del trabajador a los vales de consumo.
        
        Parámetros:
            db (Session): Sesión de base de datos.
            rut (str): RUT del trabajador a reactivar.
            
        Retorna:
            bool: True si la activación fue exitosa, False si no existe el RUT.
        """
        trabajador = TrabajadorRepository.obtener_por_rut(db, rut)
        if not trabajador:
            return False
        trabajador.estado = 1
        db.commit()
        return True

    @staticmethod
    def listar_todos(db: Session):
        """
        Recupera todos los trabajadores de la base de datos cruzados con sus respectivas áreas contables.
        
        Consulta SQL equivalente:
            SELECT t.*, a.* FROM trabajador t
            LEFT OUTER JOIN pertenece p ON t.rut = p.rut
            LEFT OUTER JOIN area a ON p.codigo_a = a.codigo_a;
            
        Utiliza 'outerjoin' en lugar de 'join' para asegurar que, si existe un trabajador
        sin un área asignada temporalmente, sea retornado en los listados generales en lugar de quedar excluido.
        
        Parámetros:
            db (Session): Sesión activa de SQLAlchemy.
            
        Retorna:
            list[tuple[Trabajador, Area]]: Lista de tuplas conteniendo el Trabajador y su respectiva Area.
        """
        return db.query(Trabajador, Area).\
            outerjoin(Pertenece, Trabajador.rut == Pertenece.rut).\
            outerjoin(Area, Pertenece.codigo_a == Area.codigo_a).all()

    @staticmethod
    def buscar_por_filtro(db: Session, query: str):
        """
        Filtra trabajadores de forma dinámica en base a una cadena de texto (ilike).
        
        Criterios de Búsqueda:
            Busca coincidencias parciales e insensibles a mayúsculas/minúsculas en:
            - 'rut' (ej. "12345678")
            - 'nombres' (ej. "Carlos")
            - 'apellido_p' (ej. "González")
            - 'apellido_m' (ej. "Pérez")
            
        Parámetros:
            db (Session): Sesión activa de SQLAlchemy.
            query (str): Subcadena de búsqueda.
            
        Retorna:
            list[tuple[Trabajador, Area]]: Lista filtrada de tuplas (Trabajador, Area).
        """
        if not query:
            return TrabajadorRepository.listar_todos(db)
        
        q = f"%{query}%"
        return db.query(Trabajador, Area).\
            outerjoin(Pertenece, Trabajador.rut == Pertenece.rut).\
            outerjoin(Area, Pertenece.codigo_a == Area.codigo_a).\
            filter(
                (Trabajador.rut.ilike(q)) |
                (Trabajador.nombres.ilike(q)) |
                (Trabajador.apellido_p.ilike(q)) |
                (Trabajador.apellido_m.ilike(q))
            ).all()

