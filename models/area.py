# -*- coding: utf-8 -*-
from sqlalchemy import Column, String, Integer
from config.database import Base

class Area(Base):
    """
    Modelo de Base de Datos para la entidad 'Area'.
    
    Esta clase representa la tabla 'area' en la base de datos relacional.
    Almacena la información de las distintas áreas o departamentos de la organización.
    Esta entidad es fundamental para la integración con sistemas corporativos como SAP, 
    ya que asocia a cada trabajador con un centro de costo, centro de beneficio (CEBE) 
    y cuenta contable específicos para la imputación de gastos de colaciones.
    
    Atributos de la Clase (Columnas de la Base de Datos):
    ----------------------------------------------------
    codigo_a (Integer): 
        Clave primaria de la tabla. Autoincremental. Código identificador único del área.
    detalle (String): 
        Descripción detallada del área (ej. "OPERACIONES", "ADMINISTRACION"). 
        Longitud máxima de 150 caracteres. No nula.
    cuenta (Integer): 
        Código de la Cuenta Contable de SAP asociada al área. Se utiliza en los reportes de 
        contabilidad para imputar los costos de alimentación. No nulo.
    centro (String): 
        Código del Centro de Costos SAP (CeCo) que absorbe los gastos generados por este departamento. 
        Longitud máxima de 50 caracteres. No nulo.
    cebe (String): 
        Centro de Beneficio (CEBE) en SAP. Permite agrupar los resultados financieros del área. 
        Longitud máxima de 50 caracteres. No nulo.
    nombre (String): 
        Nombre corto o alternativo asignado al área para facilitar su selección en las pantallas del sistema. 
        Longitud máxima de 100 caracteres. Permite nulos.
    estado (Integer): 
        Estado lógico del área en el sistema. Por defecto es 1 (Activo). 
        Un valor de 0 (Inactivo) impide asociar nuevos trabajadores a esta área o usarla en operaciones activas.
    """
    __tablename__ = 'area'
    
    codigo_a = Column(Integer, primary_key=True, autoincrement=True)
    detalle = Column(String(150), nullable=False)
    cuenta = Column(Integer, nullable=False)      # Cuenta contable SAP
    centro = Column(String(50), nullable=False)     # Centro de Costo SAP
    cebe = Column(String(50), nullable=False)       # Centro de Beneficio (CEBE) SAP
    nombre = Column(String(100), nullable=True)
    estado = Column(Integer, default=1)  # 1: Activo, 0: Inactivo

    def __repr__(self):
        """
        Representación formal en cadena de la instancia del Área.
        
        Muestra el código interno junto con el nombre o detalle del área, facilitando
        la identificación rápida del objeto durante tareas de desarrollo y depuración.
        """
        return f'<Area({self.codigo_a} - {self.nombre or self.detalle})>'

    def to_dict(self):
        """
        Convierte la instancia de la entidad Área a un diccionario de Python estándar.
        
        Permite transferir de forma limpia los datos del área a las tablas, formularios 
        y componentes de la interfaz de usuario de administración (PyQt6).
        
        Retorna:
            dict: Representación estructurada del área con llaves de tipo String y valores nativos.
        """
        return {
            'codigo_a': self.codigo_a,
            'detalle': self.detalle,
            'cuenta': self.cuenta,
            'centro': self.centro,
            'cebe': self.cebe,
            'nombre': self.nombre,
            'estado': self.estado
        }

