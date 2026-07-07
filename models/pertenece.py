# -*- coding: utf-8 -*-
from sqlalchemy import Column, Integer, String, ForeignKey
from sqlalchemy.orm import relationship
from config.database import Base

class Pertenece(Base):
    """
    Modelo de Base de Datos para la relación asociativa 'Pertenece'.
    
    Esta clase representa la tabla 'pertenece' en la base de datos relacional.
    Funciona como una tabla intermedia o de asignación que vincula a un Trabajador 
    con un Área específica dentro de la organización. Esto permite registrar 
    históricamente o de manera activa a qué departamento o centro de costo 
    pertenece cada empleado.
    
    Atributos de la Clase (Columnas de la Base de Datos):
    ----------------------------------------------------
    codigo_p (Integer): 
        Clave primaria de la tabla. Autoincremental. Identificador único del registro de pertenencia.
    rut (String): 
        RUT del trabajador. Clave foránea que referencia a 'trabajador.rut'. 
        Configurada con 'ondelete=CASCADE' para que, si se elimina al trabajador, 
        se eliminen automáticamente sus registros de pertenencia relacionados. Longitud máxima de 12 caracteres. No nula.
    codigo_a (Integer): 
        Código del área. Clave foránea que referencia a 'area.codigo_a'. 
        Configurada con 'ondelete=CASCADE' para que, si se elimina un área, 
        se limpien automáticamente los vínculos asociados. No nula.
        
    Relaciones de SQLAlchemy (ORM):
    -------------------------------
    trabajador (relationship):
        Relación bidireccional con el modelo 'Trabajador'. Crea una propiedad dinámica en 'Trabajador' 
        denominada 'pertenencias' para acceder a todas sus asociaciones de área.
    area (relationship):
        Relación bidireccional con el modelo 'Area'. Crea una propiedad dinámica en 'Area' 
        denominada 'pertenencias' para listar todos los trabajadores asociados a este centro de costos.
    """
    __tablename__ = 'pertenece'
    
    codigo_p = Column(Integer, primary_key=True, autoincrement=True)
    rut = Column(String(12), ForeignKey('trabajador.rut', ondelete='CASCADE'), nullable=False)
    codigo_a = Column(Integer, ForeignKey('area.codigo_a', ondelete='CASCADE'), nullable=False)

    # Relaciones ORM mapeadas para facilitar el acceso rápido a los datos de las entidades vinculadas
    trabajador = relationship('Trabajador', backref='pertenencias')
    area = relationship('Area', backref='pertenencias')

    def __repr__(self):
        """
        Representación formal en cadena de la relación Pertenece.
        
        Permite visualizar de manera rápida en consola o logs el enlace directo 
        entre el RUT de un trabajador y el código del área asignada.
        """
        return f'<Pertenece({self.rut} -> Area {self.codigo_a})>'

