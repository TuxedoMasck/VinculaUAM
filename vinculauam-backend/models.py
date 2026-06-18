from sqlalchemy import Boolean, Column, Integer, String, ForeignKey, Text
from database import Base

class Usuario(Base):
    __tablename__ = "usuarios"
    id = Column(Integer, primary_key=True, index=True)
    nombre = Column(String)
    email = Column(String, unique=True)
    # Roles: 'coordinacion', 'estudiante', 'lider_comunitario'
    rol = Column(String) 

class Proyecto(Base):
    __tablename__ = "proyectos"
    id = Column(Integer, primary_key=True, index=True)
    titulo = Column(String)
    descripcion = Column(Text)
    horas = Column(Integer, default=0) 
    estado = Column(String, default="Disponible") # Disponible, Activo, Completado
    lider_id = Column(Integer, ForeignKey("usuarios.id"))

class Postulacion(Base):
    __tablename__ = "postulaciones"
    id = Column(Integer, primary_key=True, index=True)
    proyecto_id = Column(Integer, ForeignKey("proyectos.id"))
    estudiante_id = Column(Integer, ForeignKey("usuarios.id"))
    estado = Column(String, default="pendiente") # pendiente, aprobado, rechazado

class Mensaje(Base):
    __tablename__ = "mensajes"
    id = Column(Integer, primary_key=True, index=True)
    contenido = Column(Text)
    emisor_id = Column(Integer, ForeignKey("usuarios.id"))
    proyecto_id = Column(Integer, ForeignKey("proyectos.id"))

class HorasServicio(Base):
    __tablename__ = "horas_servicio"
    id = Column(Integer, primary_key=True, index=True)
    estudiante_id = Column(Integer, ForeignKey("usuarios.id"))
    proyecto_id = Column(Integer, ForeignKey("proyectos.id"))
    horas = Column(Integer)
    descripcion = Column(Text)
    fecha = Column(String)
    estado = Column(String, default="pendiente")

class Notificacion(Base):
    __tablename__ = "notificaciones"
    id = Column(Integer, primary_key=True, index=True)
    usuario_id = Column(Integer, ForeignKey("usuarios.id"))
    mensaje = Column(Text)
    leido = Column(Boolean, default=False)
    fecha = Column(String)