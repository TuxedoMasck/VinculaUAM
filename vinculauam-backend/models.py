from sqlalchemy import Boolean, Column, Integer, String, ForeignKey, Text, DateTime
from datetime import datetime
from database import Base

class Usuario(Base):
    __tablename__ = "usuarios"
    id = Column(Integer, primary_key=True, index=True)
    nombre = Column(String)
    email = Column(String, unique=True)
    rol = Column(String)  # 'estudiante' | 'lider_comunitario' | 'coordinacion'
    password = Column(String, nullable=True)  # alumno: login con contraseña
    matricula = Column(String, nullable=True)  # solo alumnos
    telefono = Column(String, nullable=True)  # líder: login con token
    carrera = Column(String, nullable=True)
    trimestre = Column(String, nullable=True)
    comunidad = Column(String, nullable=True)  # solo líderes
    activo = Column(Boolean, default=False)  # False hasta aprobación

class Proyecto(Base):
    __tablename__ = "proyectos"
    id = Column(Integer, primary_key=True, index=True)
    titulo = Column(String)
    descripcion = Column(Text)
    lider_id = Column(Integer, ForeignKey("usuarios.id"))
    comunidad = Column(String)  # 'San Lorenzo Acopilco'
    alcaldia = Column(String, default="Cuajimalpa de Morelos, CDMX")
    areas = Column(String)  # 'Computación, Medio ambiente'
    cupos_totales = Column(Integer, default=5)
    cupos_ocupados = Column(Integer, default=0)
    duracion_meses = Column(Integer, default=4)
    fecha_cierre = Column(String)
    estado = Column(String, default="enviada")  # enviada | revision | aceptada | activa | completada | archivada

class Postulacion(Base):
    __tablename__ = "postulaciones"
    id = Column(Integer, primary_key=True, index=True)
    proyecto_id = Column(Integer, ForeignKey("proyectos.id"))
    estudiante_id = Column(Integer, ForeignKey("usuarios.id"))
    estado = Column(String, default="pendiente") # enviada, revision, etc.
    # Campos derivados de la Prioridad 4 del contrato de API:
    fecha_inicio = Column(String, nullable=True)
    horas_semana = Column(Integer, nullable=True)
    modalidad = Column(String, nullable=True)

class Mensaje(Base):
    __tablename__ = "mensajes"
    id = Column(Integer, primary_key=True, index=True)
    contenido = Column(Text)
    emisor_id = Column(Integer, ForeignKey("usuarios.id"))
    receptor_id = Column(Integer, ForeignKey("usuarios.id"))
    proyecto_id = Column(Integer, ForeignKey("proyectos.id"))
    fecha = Column(DateTime, default=datetime.utcnow)
    leido = Column(Boolean, default=False)

class HorasServicio(Base):
    __tablename__ = "horas_servicio"
    id = Column(Integer, primary_key=True, index=True)
    estudiante_id = Column(Integer, ForeignKey("usuarios.id"))
    proyecto_id = Column(Integer, ForeignKey("proyectos.id"))
    horas = Column(Integer)
    descripcion = Column(Text)
    fecha = Column(String)
    estado = Column(String, default="pendiente")
    evidencia_url = Column(String, nullable=True) # NUEVO: prueba subida

class Constancia(Base): # TABLA NUEVA
    __tablename__ = "constancias"
    id = Column(Integer, primary_key=True, index=True)
    estudiante_id = Column(Integer, ForeignKey("usuarios.id"))
    proyecto_id = Column(Integer, ForeignKey("proyectos.id"))
    folio = Column(String, unique=True) # VUA-2026-0847
    horas_totales = Column(Integer)
    validada_por = Column(Integer, ForeignKey("usuarios.id"))
    fecha_emision = Column(DateTime, default=datetime.utcnow)

class SolicitudRegistro(Base): # TABLA NUEVA
    __tablename__ = "solicitudes_registro"
    id = Column(Integer, primary_key=True, index=True)
    nombre = Column(String)
    email = Column(String) # debe terminar en @cua.uam.mx
    matricula = Column(String)
    password = Column(String)
    carrera = Column(String)
    historial_url = Column(String, nullable=True) # PDF subido
    estado = Column(String, default="pendiente") # pendiente | aprobada | rechazada
    fecha = Column(DateTime, default=datetime.utcnow)

class Notificacion(Base):
    __tablename__ = "notificaciones"
    id = Column(Integer, primary_key=True, index=True)
    usuario_id = Column(Integer, ForeignKey("usuarios.id"))
    mensaje = Column(Text)
    leido = Column(Boolean, default=False)
    fecha = Column(String)