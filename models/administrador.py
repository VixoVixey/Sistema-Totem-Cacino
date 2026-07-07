# -*- coding: utf-8 -*-
from sqlalchemy import Column, String, Integer, DateTime, Boolean
from sqlalchemy.sql import func
from config.database import Base
from datetime import datetime

class Administrador(Base):
    """
    Modelo de Base de Datos para la entidad 'Administrador'.
    
    Esta clase representa la tabla 'administrador' en la base de datos relacional.
    Maneja las credenciales y el estado de los usuarios administradores del sistema casino,
    quienes tienen privilegios para gestionar trabajadores, áreas, colaciones y vales.
    
    Atributos de la Clase (Columnas de la Base de Datos):
    ----------------------------------------------------
    id (Integer): 
        Clave primaria de la tabla. Autoincremental. Identificador único interno para cada administrador.
    usuario (String): 
        Nombre de usuario único para el inicio de sesión. Longitud máxima de 50 caracteres. 
        Indexado para optimizar búsquedas rápidas durante la autenticación. No nulo.
    password (String): 
        Contraseña del administrador. Almacenada de forma segura utilizando hashes y salts 
        (por ejemplo, a través de bcrypt) con una longitud máxima de 255 caracteres. No nula.
    nombre (String): 
        Nombre completo o descriptivo del administrador para propósitos de visualización en la interfaz. 
        Longitud máxima de 100 caracteres. No nulo.
    email (String): 
        Dirección de correo electrónico del administrador. Campo opcional (permite nulos) para notificaciones. 
        Longitud máxima de 100 caracteres.
    activo (Boolean): 
        Flag de estado para indicar si la cuenta está activa. Permite la desactivación lógica del usuario 
        sin eliminar su historial en la base de datos. Por defecto es True.
    fecha_creacion (DateTime): 
        Fecha y hora en que se creó la cuenta del administrador. Se autodefine con el instante actual UTC.
    fecha_ultimo_acceso (DateTime): 
        Fecha y hora de la última sesión iniciada con éxito por este administrador. Permite nulos si nunca ha ingresado.
    """
    __tablename__ = 'administrador'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    usuario = Column(String(50), unique=True, nullable=False, index=True)
    password = Column(String(255), nullable=False)  # Hash + Salt
    nombre = Column(String(100), nullable=False)
    email = Column(String(100), nullable=True)
    activo = Column(Boolean, default=True)
    fecha_creacion = Column(DateTime, default=datetime.utcnow)
    fecha_ultimo_acceso = Column(DateTime, nullable=True)
    
    def __repr__(self):
        """
        Representación formal en cadena del objeto Administrador.
        
        Útil para depuración y registros del sistema (logging), facilitando la 
        identificación visual del administrador mediante su nombre de usuario.
        """
        return f'<Administrador({self.usuario})>'
    
    def to_dict(self):
        """
        Convierte la instancia del modelo Administrador en un diccionario de Python estándar.
        
        Este método es esencial para la serialización de datos (por ejemplo, para transferir
        información a componentes de la interfaz gráfica PyQt6 o respuestas de API). 
        Las fechas se formatean bajo la norma estándar ISO 8601 para asegurar compatibilidad.
        
        Retorna:
            dict: Representación estructurada del administrador con tipos de datos nativos.
        """
        return {
            'id': self.id,
            'usuario': self.usuario,
            'nombre': self.nombre,
            'email': self.email,
            'activo': self.activo,
            'fecha_creacion': self.fecha_creacion.isoformat() if self.fecha_creacion else None,
            'fecha_ultimo_acceso': self.fecha_ultimo_acceso.isoformat() if self.fecha_ultimo_acceso else None
        }

