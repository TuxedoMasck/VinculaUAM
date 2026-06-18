from fastapi import FastAPI, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from database import engine, Base, get_db, SessionLocal
import models
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(title="VinculaUAM API")

# --- PERMISOS CORS ---
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# --- CREACIÓN DE TABLAS Y USUARIOS AL INICIAR ---
@app.on_event("startup")
async def startup():
    # 1. Crear tablas si no existen
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    print("Tablas creadas y conexión exitosa a la BD.")

    # 2. Insertar usuarios base de prueba si la tabla está vacía
    async with SessionLocal() as db:
        resultado = await db.execute(select(models.Usuario))
        if not resultado.scalars().first():
            print("Poblando base de datos con usuarios de prueba...")
            usuarios_base = [
                models.Usuario(nombre="Karen Rivas", email="karen@uam.mx", rol="estudiante"),
                models.Usuario(nombre="Don Miguel Hernández", email="miguel@comunidad.mx", rol="lider_comunitario"),
                models.Usuario(nombre="Lic. Claudia Torres", email="claudia@uam.mx", rol="coordinacion")
            ]
            db.add_all(usuarios_base)
            await db.commit()
            print("¡Usuarios base creados con éxito!")

@app.get("/")
async def root():
    return {"mensaje": "VinculaUAM API en línea"}

# --- MOLDES DE DATOS (PYDANTIC) ---
class ProyectoNuevo(BaseModel):
    titulo: str
    descripcion: str
    horas: int = 120
    lider_id: int # ¡Agregamos esta línea para exigir el ID del autor!

class PostulacionNueva(BaseModel):
    proyecto_id: int
    estudiante_id: int 

class LoginRequest(BaseModel):
    email: str

# --- RUTA DE LOGIN ---
@app.post("/login")
async def login(credenciales: LoginRequest, db: AsyncSession = Depends(get_db)):
    resultado = await db.execute(select(models.Usuario).where(models.Usuario.email == credenciales.email))
    usuario = resultado.scalars().first()
    
    if not usuario:
        raise HTTPException(status_code=404, detail="El correo no está registrado.")
    
    return {
        "id": usuario.id,
        "nombre": usuario.nombre,
        "email": usuario.email,
        "rol": usuario.rol
    }

# --- RUTAS PARA PROYECTOS ---
@app.get("/proyectos")
async def obtener_proyectos(db: AsyncSession = Depends(get_db)):
    resultado = await db.execute(select(models.Proyecto))
    proyectos = resultado.scalars().all()
    return proyectos

@app.post("/proyectos")
async def crear_proyecto(proyecto: ProyectoNuevo, db: AsyncSession = Depends(get_db)):
    nuevo_proyecto = models.Proyecto(
        titulo=proyecto.titulo,
        descripcion=proyecto.descripcion,
        horas=proyecto.horas,
        estado="Disponible",
        lider_id=proyecto.lider_id # ¡Asignamos el ID real que llega desde el frontend!
    )
    db.add(nuevo_proyecto)
    await db.commit()
    await db.refresh(nuevo_proyecto)
    return {"mensaje": "Proyecto guardado", "id": nuevo_proyecto.id}

# --- RUTA PARA POSTULACIONES ---
@app.post("/postulaciones")
async def crear_postulacion(postulacion: PostulacionNueva, db: AsyncSession = Depends(get_db)):
    nueva_postulacion = models.Postulacion(
        proyecto_id=postulacion.proyecto_id,
        estudiante_id=postulacion.estudiante_id, 
        estado="pendiente"
    )
    db.add(nueva_postulacion)
    await db.commit()
    return {"mensaje": "Postulación enviada exitosamente"}

# --- NUEVO MOLDE PARA ACTUALIZAR ESTADOS ---
class EstadoPostulacion(BaseModel):
    estado: str

# --- RUTA PARA LEER LAS POSTULACIONES (CON NOMBRES REALES) ---
@app.get("/postulaciones")
async def obtener_postulaciones(db: AsyncSession = Depends(get_db)):
    # Usamos JOIN para cruzar las tablas y obtener texto en lugar de solo IDs
    query = (
        select(
            models.Postulacion.id,
            models.Postulacion.estado,
            models.Proyecto.titulo.label("proyecto"),
            models.Usuario.nombre.label("estudiante")
        )
        .join(models.Proyecto, models.Postulacion.proyecto_id == models.Proyecto.id)
        .join(models.Usuario, models.Postulacion.estudiante_id == models.Usuario.id)
    )
    resultado = await db.execute(query)
    
    # Convertimos el resultado en una lista limpia para React
    lista = []
    for fila in resultado.all():
        lista.append({
            "id": fila.id,
            "estado": fila.estado,
            "proyecto": fila.proyecto,
            "estudiante": fila.estudiante
        })
    return lista

# --- RUTA PARA ACTUALIZAR EL ESTADO (APROBAR/RECHAZAR) ---
@app.put("/postulaciones/{postulacion_id}")
async def actualizar_estado_postulacion(postulacion_id: int, datos: EstadoPostulacion, db: AsyncSession = Depends(get_db)):
    resultado = await db.execute(select(models.Postulacion).where(models.Postulacion.id == postulacion_id))
    postulacion = resultado.scalars().first()
    
    if not postulacion:
        raise HTTPException(status_code=404, detail="Postulación no encontrada")
        
    postulacion.estado = datos.estado
    await db.commit()
    return {"mensaje": f"Postulación actualizada a {datos.estado}"}