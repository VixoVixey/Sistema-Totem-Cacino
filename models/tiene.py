# -*- coding: utf-8 -*-
from sqlalchemy import Column, Integer, String, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from config.database import Base

class Tiene(Base):
    """
    Modelo de Base de Datos para la entidad transaccional 'Tiene'.
    
    Esta clase representa la tabla 'tiene' en la base de datos relacional.
    Es la entidad principal de transacciones del sistema (el "Vale" o "Ticket"). 
    Registra cada vez que un trabajador consume una colación en el casino.
    Asocia de forma inmutable el trabajador, la colación consumida, el área de cargo para el gasto,
    y la fecha/hora exacta de la transacción.
    
    Regla de Integridad Referencial:
    Todas las claves foráneas tienen configurado 'ondelete=RESTRICT'. Esto impide que un administrador
    elimine un trabajador, un área o una colación si estos ya cuentan con vales de consumo registrados en el 
    sistema, garantizando la consistencia y la trazabilidad histórica de los reportes y auditorías contables.
    
    Atributos de la Clase (Columnas de la Base de Datos):
    ----------------------------------------------------
    codigo_t (Integer): 
        Clave primaria de la tabla. Autoincremental. Representa el número de ticket o vale único de consumo.
    codigo_c (Integer): 
        Código de la colación consumida. Referencia foránea a 'colacion.codigo_c'. No nula.
    codigo_a (Integer): 
        Código del área a la que se le carga el consumo. Referencia foránea a 'area.codigo_a'. No nula.
    rut (String): 
        RUT del trabajador que consumió la colación. Referencia foránea a 'trabajador.rut'. 
        Longitud máxima de 12 caracteres. No nula.
    fecha (DateTime): 
        Fecha y hora exacta en la que se emitió el vale. Se autodefine con la hora del servidor de base de datos 
        (func.now()) al insertar el registro. No nula.
        
    Relaciones de SQLAlchemy (ORM):
    -------------------------------
    trabajador (relationship):
        Enlace directo al modelo 'Trabajador'. Agrega la propiedad dinámica 'vales' al modelo 'Trabajador'
        para listar todos sus vales emitidos.
    area (relationship):
        Enlace directo al modelo 'Area'. Agrega la propiedad dinámica 'vales' al modelo 'Area'
        para auditar todos los consumos imputados a ese departamento.
    colacion (relationship):
        Enlace directo al modelo 'Colacion'. Agrega la propiedad dinámica 'vales' al modelo 'Colacion'
        para ver cuántas veces se ha consumido dicho menú o plato.
    """
    __tablename__ = 'tiene'
    
    codigo_t = Column(Integer, primary_key=True, autoincrement=True)
    codigo_c = Column(Integer, ForeignKey('colacion.codigo_c', ondelete='RESTRICT'), nullable=False)
    codigo_a = Column(Integer, ForeignKey('area.codigo_a', ondelete='RESTRICT'), nullable=False)
    rut = Column(String(12), ForeignKey('trabajador.rut', ondelete='RESTRICT'), nullable=False)
    fecha = Column(DateTime, default=func.now(), nullable=False)
    valor = Column(Integer, default=0, server_default="0", nullable=False)

    # Relaciones ORM mapeadas para navegación ágil y generación de reportes consolidados
    trabajador = relationship('Trabajador', backref='vales')
    area = relationship('Area', backref='vales')
    colacion = relationship('Colacion', backref='vales')

    def __repr__(self):
        """
        Representación formal en cadena de la transacción 'Tiene' (Vale).
        
        Permite identificar de un vistazo en consola el número de ticket (codigo_t), 
        el RUT del trabajador consumidor y el código de la colación correspondiente.
        """
        return f'<Tiene(Ticket {self.codigo_t}: RUT {self.rut}, Colacion {self.codigo_c})>'

    def to_dict(self):
        """
        Convierte la transacción actual a un diccionario estándar de Python.
        
        Útil para la transferencia de registros de consumo hacia las tablas de la 
        interfaz de administración o al motor de reportes.
        
        Retorna:
            dict: Representación estructurada del vale con marcas de tiempo en formato ISO 8601.
        """
        return {
            'codigo_t': self.codigo_t,
            'codigo_c': self.codigo_c,
            'codigo_a': self.codigo_a,
            'rut': self.rut,
            'fecha': self.fecha.isoformat() if self.fecha else None,
            'valor': self.valor
        }

