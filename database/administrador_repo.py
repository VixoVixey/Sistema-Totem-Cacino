# -*- coding: utf-8 -*-
from sqlalchemy.orm import Session
from models.administrador import Administrador
from bcrypt import hashpw, checkpw, gensalt

class AdministradorRepository:
    """
    Repositorio de Acceso a Datos para el modelo Administrador.
    
    Esta clase implementa el patrón Repository, encapsulando todas las consultas
    SQL y transacciones de base de datos relacionadas con los administradores del sistema.
    Aísla la lógica de negocio de PyQt6 del motor ORM (SQLAlchemy) y gestiona la seguridad
    criptográfica de las contraseñas.
    
    Métodos Estáticos:
        Todos los métodos de este repositorio están declarados como '@staticmethod', lo que permite
        invocarlos directamente sin necesidad de instanciar la clase repositorio, inyectando
        la sesión activa 'db' como primer argumento.
    """
    
    @staticmethod
    def crear_administrador(db: Session, usuario: str, password: str, nombre: str, email: str = None) -> Administrador:
        """
        Crea e inserta un nuevo Administrador en la base de datos aplicando hashing criptográfico.
        
        Regla de Seguridad (Criptografía):
            Nunca se almacena la contraseña en texto plano. Se genera una sal aleatoria (salt) 
            mediante 'gensalt()' y se hashea usando bcrypt con 'hashpw()'. El hash resultante se 
            guarda en formato UTF-8 listo para su persistencia segura.
        
        Parámetros:
            db (Session): Sesión activa de SQLAlchemy para coordinar la transacción.
            usuario (str): Nombre de usuario único para la cuenta.
            password (str): Contraseña en texto plano ingresada en el formulario de creación.
            nombre (str): Nombre completo del administrador.
            email (str, opcional): Dirección de correo electrónico.
            
        Retorna:
            Administrador: La instancia del modelo Administrador guardada y refrescada con su ID generado.
        """
        # Codificar contraseña a bytes, hashearla con sal generada por bcrypt y decodificar a string
        password_hash = hashpw(password.encode('utf-8'), gensalt()).decode('utf-8')
        
        admin = Administrador(
            usuario=usuario,
            password=password_hash,
            nombre=nombre,
            email=email
        )
        db.add(admin)
        db.commit()          # Confirma los cambios físicamente en PostgreSQL
        db.refresh(admin)    # Carga de nuevo la instancia desde la base de datos para obtener el ID autoincremental
        return admin
    
    @staticmethod
    def obtener_por_usuario(db: Session, usuario: str) -> Administrador:
        """
        Busca y retorna un administrador activo en base a su nombre de usuario.
        
        Consulta SQL equivalente:
            SELECT * FROM administrador WHERE usuario = :usuario AND activo = true LIMIT 1;
            
        Parámetros:
            db (Session): Sesión activa de SQLAlchemy.
            usuario (str): Nombre de usuario a buscar.
            
        Retorna:
            Administrador: El objeto Administrador si se encuentra activo, None en caso contrario.
        """
        return db.query(Administrador).filter(
            Administrador.usuario == usuario,
            Administrador.activo == True
        ).first()
    
    @staticmethod
    def validar_credenciales(db: Session, usuario: str, password: str) -> bool:
        """
        Valida las credenciales de ingreso de un administrador de forma segura.
        
        Proceso de Validación:
            1. Busca al administrador por su nombre de usuario (solo si está activo).
            2. Si existe, verifica que la contraseña provista coincida con el hash almacenado 
               en la base de datos mediante 'checkpw()' de bcrypt.
               
        Parámetros:
            db (Session): Sesión activa de la base de datos.
            usuario (str): Nombre de usuario ingresado.
            password (str): Contraseña en texto plano a verificar.
            
        Retorna:
            bool: True si el usuario existe y la contraseña es correcta; False en caso contrario.
        """
        admin = AdministradorRepository.obtener_por_usuario(db, usuario)
        
        if not admin:
            return False
        
        # Compara de forma segura el texto plano con el hash usando bcrypt (evita ataques de temporización)
        return checkpw(password.encode('utf-8'), admin.password.encode('utf-8'))
    
    @staticmethod
    def obtener_por_id(db: Session, admin_id: int) -> Administrador:
        """
        Obtiene un administrador específico mediante su identificador numérico interno (ID).
        
        Parámetros:
            db (Session): Sesión activa de SQLAlchemy.
            admin_id (int): Identificador único (clave primaria) a buscar.
            
        Retorna:
            Administrador: Objeto Administrador correspondiente, o None si no existe.
        """
        return db.query(Administrador).filter(Administrador.id == admin_id).first()
    
    @staticmethod
    def listar_todos(db: Session):
        """
        Recupera el listado completo de todos los administradores con estado activo.
        
        Parámetros:
            db (Session): Sesión activa de SQLAlchemy.
            
        Retorna:
            list[Administrador]: Colección de todas las instancias de Administrador activas.
        """
        return db.query(Administrador).filter(Administrador.activo == True).all()
    
    @staticmethod
    def actualizar(db: Session, admin_id: int, **kwargs) -> Administrador:
        """
        Actualiza selectivamente los atributos de un administrador existente.
        
        Lógica:
            Busca al administrador por ID. Si existe, recorre los argumentos nombrados 
            enviados en 'kwargs' y actualiza de forma dinámica las propiedades correspondientes 
            en el modelo (omitiendo valores nulos).
            
        Parámetros:
            db (Session): Sesión activa de la base de datos.
            admin_id (int): Clave primaria del administrador a modificar.
            **kwargs: Parámetros clave-valor con los nuevos atributos (ej. nombre="Juan", email="juan@mail.com").
            
        Retorna:
            Administrador: El objeto actualizado y refrescado, o None si no existía el ID provisto.
        """
        admin = AdministradorRepository.obtener_por_id(db, admin_id)
        if not admin:
            return None
        
        for key, value in kwargs.items():
            if value is not None and hasattr(admin, key):
                setattr(admin, key, value)
        
        db.commit()
        db.refresh(admin)
        return admin
    
    @staticmethod
    def desactivar(db: Session, admin_id: int) -> bool:
        """
        Desactiva de forma lógica (Soft Delete) a un administrador del sistema.
        
        Regla de Negocio (Eliminación Lógica):
            Para mantener el historial e integridad referencial en la base de datos, 
            los registros no se eliminan físicamente (DELETE). En su lugar, se actualiza el 
            atributo 'activo' a False. Esto revoca inmediatamente su acceso al sistema y lo 
            excluye de listados ordinarios.
            
        Parámetros:
            db (Session): Sesión de la base de datos.
            admin_id (int): ID del administrador a desactivar.
            
        Retorna:
            bool: True si la desactivación fue exitosa, False si el administrador no existía.
        """
        admin = AdministradorRepository.obtener_por_id(db, admin_id)
        if not admin:
            return False
        
        admin.activo = False
        db.commit()
        return True

