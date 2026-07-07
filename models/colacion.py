# -*- coding: utf-8 -*-
from sqlalchemy import Column, String, Integer
from config.database import Base

class Colacion(Base):
    """
    Modelo de Base de Datos para la entidad 'Colacion'.
    
    Esta clase representa la tabla 'colacion' en la base de datos relacional.
    Define las opciones de alimentación (menús, servicios o platos) disponibles 
    en el casino corporativo (por ejemplo: "ALMUERZO", "CENA", "DESAYUNO") junto con sus 
    respectivos costos asociados.
    
    Atributos de la Clase (Columnas de la Base de Datos):
    ----------------------------------------------------
    codigo_c (Integer): 
        Clave primaria de la tabla. Autoincremental. Código identificador único de la colación.
    descripcion (String): 
        Nombre o descripción de la colación (ej. "ALMUERZO CASINO", "COLACION EXTRA"). 
        Longitud máxima de 100 caracteres. No nula.
    monto (Integer): 
        Valor o costo unitario monetario cobrado por la colación. Utilizado en cálculos de facturación,
        subsidios y auditorías de consumo. No nulo.
    estado (Integer): 
        Estado de la colación en el casino. Por defecto es 1 (Activo). 
        Un valor de 0 (Inactivo) representa que la opción ya no está en el menú disponible del casino 
        y no se puede seleccionar en nuevos vales.
    """
    __tablename__ = 'colacion'
    
    codigo_c = Column(Integer, primary_key=True, autoincrement=True)
    descripcion = Column(String(100), nullable=False)
    monto = Column(Integer, nullable=False)  # Valor/monto de la colación
    estado = Column(Integer, default=1)  # 1: Activo, 0: Inactivo
    limite_defecto = Column(Integer, default=0, server_default="0", nullable=False)

    def __repr__(self):
        """
        Representación formal en cadena de la instancia de Colación.
        
        Facilita el diagnóstico al imprimir el código, la descripción de la colación 
        y el monto asignado.
        """
        return f'<Colacion({self.codigo_c} - {self.descripcion} (${self.monto}))>'

    def to_dict(self):
        """
        Convierte la instancia de la entidad Colación a un diccionario de Python estándar.
        
        Permite formatear limpiamente los datos del menú de colaciones para su 
        consumo directo por la interfaz de administración (formularios PyQt6 y reportes).
        
        Retorna:
            dict: Representación estructurada de la colación con tipos de datos nativos.
        """
        return {
            'codigo_c': self.codigo_c,
            'descripcion': self.descripcion,
            'monto': self.monto,
            'estado': self.estado,
            'limite_defecto': self.limite_defecto
        }

