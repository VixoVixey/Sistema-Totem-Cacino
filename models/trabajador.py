# -*- coding: utf-8 -*-
from sqlalchemy import Column, String, Integer
from config.database import Base

class Trabajador(Base):
    """
    Modelo de Base de Datos para la entidad 'Trabajador'.
    
    Esta clase representa la tabla 'trabajador' en la base de datos relacional.
    Mapea la información personal y contractual básica de cada empleado autorizado 
    para consumir colaciones en el casino.
    
    Atributos de la Clase (Columnas de la Base de Datos):
    ----------------------------------------------------
    rut (String): 
        Clave primaria de la tabla. Representa el Rol Único Tributario (RUT) del trabajador en Chile.
        Indexado para búsquedas instantáneas durante la consulta en el tótem de autoatención.
        Se almacena preferiblemente en formato estandarizado (ej: "12345678-K" o limpio). Longitud máxima de 12 caracteres.
    nombres (String): 
        Nombres propios del trabajador. Longitud máxima de 100 caracteres. No nulo.
    apellido_p (String): 
        Apellido paterno del trabajador. Longitud máxima de 50 caracteres. No nulo.
    apellido_m (String): 
        Apellido materno del trabajador. Longitud máxima de 50 caracteres. No nulo.
    estado (Integer): 
        Estado actual de habilitación del trabajador en el casino. Por defecto es 1 (Activo).
        Si el valor es 0 (Inactivo / Bloqueado), el sistema del tótem le denegará el acceso al 
        menú y la generación de vales (por ejemplo, si el empleado ya no trabaja en la empresa).
    """
    __tablename__ = 'trabajador'
    
    rut = Column(String(12), primary_key=True, index=True)  # Formato limpio o formateado (ej: 12345678-K)
    nombres = Column(String(100), nullable=False)
    apellido_p = Column(String(50), nullable=False)
    apellido_m = Column(String(50), nullable=False)
    estado = Column(Integer, default=1)  # 1: Activo, 0: Inactivo

    def __repr__(self):
        """
        Representación formal en cadena de la instancia del Trabajador.
        
        Permite identificar al trabajador mediante su RUT y nombre completo en 
        registros del sistema y depuración.
        """
        return f'<Trabajador({self.rut} - {self.nombres} {self.apellido_p})>'

    def to_dict(self):
        """
        Convierte la instancia del Trabajador en un diccionario estándar de Python.
        
        Útil para poblar campos de formularios y celdas en las tablas de la interfaz
        de administración de PyQt6.
        
        Retorna:
            dict: Representación estructurada del trabajador con llaves de tipo String y valores nativos.
        """
        return {
            'rut': self.rut,
            'nombres': self.nombres,
            'apellido_p': self.apellido_p,
            'apellido_m': self.apellido_m,
            'estado': self.estado
        }

