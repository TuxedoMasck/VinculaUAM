from contextlib import asynccontextmanager
from fastapi import FastAPI, Depends, HTTPException, File, UploadFile, Form, WebSocket, WebSocketDisconnect
import os
import shutil
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from fastapi.middleware.cors import CORSMiddleware
import random # Para simular el token
from typing import Optional

from database import engine, Base, get_db, SessionLocal
import models

# --- CREACIÓN DE TABLAS Y USUARIOS AL INICIAR (MIGRADO A LIFESPAN) ---
@asynccontextmanager
async def lifespan(app: FastAPI):
    # 1. Crear tablas si no existen
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    print("Tablas creadas y conexión exitosa a la BD SQLite.")

    # 2. Insertar usuarios base con los datos exactos que pide el contrato
    async with SessionLocal() as db:
        resultado = await db.execute(select(models.Usuario))
        if not resultado.scalars().first():
            print("Poblando base de datos con usuarios de prueba...")
            usuarios_base = [
                models.Usuario(
                    nombre="Karen Rivas Mendoza", email="karen.rivas@cua.uam.mx", 
                    rol="estudiante", password="karen123", matricula="2023450123", 
                    carrera="Ingeniería en Computación", trimestre="8° Trimestre", activo=True
                ),
                models.Usuario(
                    nombre="Don Miguel Hernández", email="miguel@comunidad.mx", 
                    rol="lider_comunitario", telefono="5512347889", 
                    comunidad="San Lorenzo Acopilco", activo=True
                ),
                models.Usuario(
                    nombre="Lic. Claudia Torres", email="claudia.torres@cua.uam.mx", 
                    rol="coordinacion", activo=True
                )
            ]
            db.add_all(usuarios_base)
            await db.commit()
            print("¡Usuarios base creados con éxito!")
    yield

app = FastAPI(title="VinculaUAM API", lifespan=lifespan)

# --- PERMISOS CORS ---
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
async def root():
    return {"mensaje": "VinculaUAM API en línea"}

# PRIORIDAD 1: AUTENTICACIÓN (CONTRATO DE API)

class LoginAlumno(BaseModel):
    matricula: str
    email: str
    password: str

class SolicitarToken(BaseModel):
    identificador: str

class VerificarToken(BaseModel):
    identificador: str
    token: str

@app.post("/login/alumno")
async def login_alumno(credenciales: LoginAlumno, db: AsyncSession = Depends(get_db)):
    if not credenciales.email.endswith("@cua.uam.mx"):
        raise HTTPException(status_code=400, detail="Debe ser un correo institucional (@cua.uam.mx).")

    resultado = await db.execute(
        select(models.Usuario).where(
            (models.Usuario.email == credenciales.email) & 
            (models.Usuario.matricula == credenciales.matricula) & 
            (models.Usuario.password == credenciales.password) &
            (models.Usuario.rol == "estudiante")
        )
    )
    usuario = resultado.scalars().first()
    
    if not usuario:
        raise HTTPException(status_code=401, detail="Credenciales inválidas.")
    
    if not usuario.activo:
        raise HTTPException(status_code=403, detail="Cuenta no aprobada por coordinación.")
    
    return {
        "id": usuario.id,
        "nombre": usuario.nombre,
        "email": usuario.email,
        "rol": usuario.rol,
        "matricula": usuario.matricula,
        "carrera": usuario.carrera,
        "trimestre": usuario.trimestre
    }

tokens_temporales = {}

@app.post("/login/token/solicitar")
async def solicitar_token(datos: SolicitarToken, db: AsyncSession = Depends(get_db)):
    resultado = await db.execute(
        select(models.Usuario).where(
            (models.Usuario.telefono == datos.identificador) | 
            (models.Usuario.email == datos.identificador)
        )
    )
    usuario = resultado.scalars().first()

    if not usuario:
        raise HTTPException(status_code=404, detail="Identificador no registrado.")

    token_generado = str(random.randint(100000, 999999))
    tokens_temporales[datos.identificador] = token_generado
    
    print(f"\n{'='*40}\nTOKEN DE SEGURIDAD PARA {datos.identificador}: {token_generado}\n{'='*40}\n")

    destino_oculto = f"**{datos.identificador[-4:]}" if len(datos.identificador) > 4 else "****"

    return {
        "enviado_a": destino_oculto,
        "metodo": "sms" if datos.identificador.isdigit() else "email",
        "expira_en": 60
    }

@app.post("/login/token/verificar")
async def verificar_token(datos: VerificarToken, db: AsyncSession = Depends(get_db)):
    token_guardado = tokens_temporales.get(datos.identificador)
    
    if not token_guardado or token_guardado != datos.token:
        raise HTTPException(status_code=401, detail="Token incorrecto o expirado.")

    resultado = await db.execute(
        select(models.Usuario).where(
            (models.Usuario.telefono == datos.identificador) | 
            (models.Usuario.email == datos.identificador)
        )
    )
    usuario = resultado.scalars().first()

    del tokens_temporales[datos.identificador]

    return {
        "id": usuario.id,
        "nombre": usuario.nombre,
        "rol": usuario.rol,
        "comunidad": usuario.comunidad if usuario.rol == "lider_comunitario" else None
    }

# PRIORIDAD 2: CATÁLOGO DE PROYECTOS

@app.get("/proyectos")
async def obtener_proyectos(
    estado: Optional[str] = None,
    area: Optional[str] = None,
    comunidad: Optional[str] = None,
    db: AsyncSession = Depends(get_db)
):
    query = select(models.Proyecto, models.Usuario).join(
        models.Usuario, models.Proyecto.lider_id == models.Usuario.id
    )

    if estado:
        query = query.where(models.Proyecto.estado == estado)
    else:
        query = query.where(models.Proyecto.estado.in_(["aceptada", "activa"]))

    if area:
        query = query.where(models.Proyecto.areas.like(f"%{area}%"))
    if comunidad:
        query = query.where(models.Proyecto.comunidad == comunidad)

    resultado = await db.execute(query)
    filas = resultado.all()

    lista_proyectos = []
    for proyecto, lider in filas:
        lista_areas = [a.strip() for a in proyecto.areas.split(",")] if proyecto.areas else []
        cupos_disponibles = (proyecto.cupos_totales or 0) - (proyecto.cupos_ocupados or 0)

        lista_proyectos.append({
            "id": proyecto.id,
            "title": proyecto.titulo,
            "community": proyecto.comunidad,
            "alcaldia": proyecto.alcaldia,
            "areas": lista_areas,
            "description": proyecto.descripcion,
            "slots": cupos_disponibles,
            "totalSlots": proyecto.cupos_totales,
            "deadline": proyecto.fecha_cierre,
            "duration": f"{proyecto.duracion_meses} meses",
            "status": proyecto.estado,
            "lider": {
                "id": lider.id,
                "nombre": lider.nombre
            }
        })

    return lista_proyectos

@app.get("/proyectos/{proyecto_id}")
async def obtener_detalle_proyecto(proyecto_id: int, db: AsyncSession = Depends(get_db)):
    query = select(models.Proyecto, models.Usuario).join(
        models.Usuario, models.Proyecto.lider_id == models.Usuario.id
    ).where(models.Proyecto.id == proyecto_id)
    
    resultado = await db.execute(query)
    fila = resultado.first()

    if not fila:
        raise HTTPException(status_code=404, detail="Proyecto no encontrado")
        
    proyecto, lider = fila
    lista_areas = [a.strip() for a in proyecto.areas.split(",")] if proyecto.areas else []
    cupos_disponibles = (proyecto.cupos_totales or 0) - (proyecto.cupos_ocupados or 0)

    return {
        "id": proyecto.id,
        "title": proyecto.titulo,
        "community": proyecto.comunidad,
        "alcaldia": proyecto.alcaldia,
        "areas": lista_areas,
        "description": proyecto.descripcion,
        "slots": cupos_disponibles,
        "totalSlots": proyecto.cupos_totales,
        "deadline": proyecto.fecha_cierre,
        "duration": f"{proyecto.duracion_meses} meses",
        "status": proyecto.estado,
        "lider": {
            "id": lider.id,
            "nombre": lider.nombre
        },
        "actividades": ["Diagnóstico inicial", "Planeación de hitos"], 
        "requisitos": ["Disponibilidad de horario", "Proactividad"], 
        "modalidad": "Híbrida", 
        "fecha_inicio": "Por definir", 
        "coordinadora": {
            "id": 3,
            "nombre": "Lic. Claudia Torres"
        }
    }

# PRIORIDAD 3: FLUJO LÍDER -> COORDINACIÓN

class SolicitarProyecto(BaseModel):
    lider_id: int
    titulo: str
    descripcion: str
    recursos: str = "" 
    contacto: str = "" 
    cupos_totales: int
    duracion_meses: int

class ActualizarEstadoProyecto(BaseModel):
    estado: str
    areas: list[str] = [] 
    comentario: str = None

@app.post("/proyectos/solicitar", status_code=201)
async def solicitar_proyecto(datos: SolicitarProyecto, db: AsyncSession = Depends(get_db)):
    descripcion_completa = f"{datos.descripcion}\nRecursos: {datos.recursos}\nContacto: {datos.contacto}"
    
    # Toma la comunidad del perfil del líder que propone
    lider = await db.get(models.Usuario, datos.lider_id)
    
    nuevo_proyecto = models.Proyecto(
        titulo=datos.titulo,
        descripcion=descripcion_completa,
        lider_id=datos.lider_id,
        comunidad=lider.comunidad if lider else None,
        cupos_totales=datos.cupos_totales,
        duracion_meses=datos.duracion_meses,
        estado="enviada"
    )
    db.add(nuevo_proyecto)
    await db.commit()
    await db.refresh(nuevo_proyecto)
    
    folio = f"VUA-2026-0{nuevo_proyecto.id + 850}"
    
    return {
        "id": nuevo_proyecto.id, 
        "folio": folio, 
        "estado": nuevo_proyecto.estado
    }

@app.get("/coordinacion/solicitudes-proyecto")
async def obtener_solicitudes_pendientes(db: AsyncSession = Depends(get_db)):
    query = select(models.Proyecto, models.Usuario).join(
        models.Usuario, models.Proyecto.lider_id == models.Usuario.id
    ).where(models.Proyecto.estado.in_(["enviada", "revision"]))
    
    resultado = await db.execute(query)
    filas = resultado.all()
    
    lista = []
    for proyecto, lider in filas:
        lista.append({
            "id": proyecto.id,
            "titulo": proyecto.titulo,
            "descripcion": proyecto.descripcion,
            "estado": proyecto.estado,
            "comunidad": proyecto.comunidad or lider.comunidad,
            "cupos_totales": proyecto.cupos_totales,
            "duracion_meses": proyecto.duracion_meses,
            "fecha_cierre": proyecto.fecha_cierre,
            "lider": {
                "id": lider.id,
                "nombre": lider.nombre
            }
        })
    return lista

@app.put("/proyectos/{proyecto_id}/estado")
async def actualizar_estado_proyecto(proyecto_id: int, datos: ActualizarEstadoProyecto, db: AsyncSession = Depends(get_db)):
    estados_validos = ["enviada", "revision", "aceptada", "activa", "completada", "archivada"]
    if datos.estado not in estados_validos:
        raise HTTPException(status_code=400, detail=f"Estado '{datos.estado}' no válido.")
        
    resultado = await db.execute(select(models.Proyecto).where(models.Proyecto.id == proyecto_id))
    proyecto = resultado.scalars().first()
    
    if not proyecto:
        raise HTTPException(status_code=404, detail="Proyecto no encontrado.")
        
    proyecto.estado = datos.estado
    
    if datos.areas:
        proyecto.areas = ", ".join(datos.areas)
        
    await db.commit()
    return {"id": proyecto.id, "estado": proyecto.estado}

# PRIORIDAD 4: POSTULACIONES (ALUMNO -> COORDINACIÓN)

class PostulacionNueva(BaseModel):
    proyecto_id: int
    estudiante_id: int 
    fecha_inicio: str 
    horas_semana: int 
    modalidad: str 

class ActualizarEstadoPostulacion(BaseModel):
    estado: str

@app.post("/postulaciones", status_code=201)
async def crear_postulacion(postulacion: PostulacionNueva, db: AsyncSession = Depends(get_db)):
    # REGLA 1: Evitar que se postule dos veces al mismo proyecto
    resultado_duplicada = await db.execute(
        select(models.Postulacion).where(
            (models.Postulacion.estudiante_id == postulacion.estudiante_id) &
            (models.Postulacion.proyecto_id == postulacion.proyecto_id)
        )
    )
    if resultado_duplicada.scalars().first():
        raise HTTPException(status_code=409, detail="Ya estás postulado a este proyecto.")

    # REGLA 2: Validar que no tenga más de 3 postulaciones activas
    resultado_activas = await db.execute(
        select(models.Postulacion).where(
            (models.Postulacion.estudiante_id == postulacion.estudiante_id) &
            (models.Postulacion.estado.in_(["enviada", "revision", "aceptada"]))
        )
    )
    postulaciones_activas = resultado_activas.scalars().all()
    
    if len(postulaciones_activas) >= 3:
        raise HTTPException(status_code=422, detail="Límite de 3 postulaciones activas alcanzado.")

    # Si pasa las validaciones, creamos la postulación
    nueva_postulacion = models.Postulacion(
        proyecto_id=postulacion.proyecto_id,
        estudiante_id=postulacion.estudiante_id,
        fecha_inicio=postulacion.fecha_inicio,
        horas_semana=postulacion.horas_semana,
        modalidad=postulacion.modalidad,
        estado="enviada" # Por contrato nace en estado 'enviada'
    )
    db.add(nueva_postulacion)
    await db.commit()
    await db.refresh(nueva_postulacion)
    
    # Generamos un folio para el frontend
    folio = f"VUA-2026-0{nueva_postulacion.id + 840}"
    
    return {
        "id": nueva_postulacion.id, 
        "folio": folio, 
        "estado": nueva_postulacion.estado
    }

@app.get("/postulaciones/estudiante/{estudiante_id}")
async def obtener_postulaciones_estudiante(estudiante_id: int, db: AsyncSession = Depends(get_db)):
    # Este endpoint reemplaza al antiguo GET general[cite: 1]
    query = (
        select(models.Postulacion, models.Proyecto)
        .join(models.Proyecto, models.Postulacion.proyecto_id == models.Proyecto.id)
        .where(models.Postulacion.estudiante_id == estudiante_id)
    )
    resultado = await db.execute(query)
    filas = resultado.all()
    
    lista = []
    for postulacion, proyecto in filas:
        folio = f"VUA-2026-0{postulacion.id + 840}"
        lista.append({
            "id": folio, # El frontend espera el folio como ID principal[cite: 1]
            "project": proyecto.titulo,
            "community": proyecto.comunidad,
            "date": "14 Jul 2026", # Simulamos la fecha para el prototipo
            "status": postulacion.estado,
            "canCancel": postulacion.estado == "enviada" # Solo true si está en enviada[cite: 1]
        })
    return lista

@app.put("/postulaciones/{postulacion_id}")
async def actualizar_estado_postulacion(postulacion_id: int, datos: ActualizarEstadoPostulacion, db: AsyncSession = Depends(get_db)):
    # Restringir los estados válidos[cite: 1]
    estados_validos = ["enviada", "revision", "aceptada", "rechazada", "cancelada"]
    if datos.estado not in estados_validos:
        raise HTTPException(status_code=400, detail="Estado no válido.")

    resultado = await db.execute(select(models.Postulacion).where(models.Postulacion.id == postulacion_id))
    postulacion = resultado.scalars().first()
    
    if not postulacion:
        raise HTTPException(status_code=404, detail="Postulación no encontrada")
        
    postulacion.estado = datos.estado
    
    # REGLA 3: Si se acepta una, rechazar las demás automáticamente[cite: 1]
    if datos.estado == "aceptada":
        otras_activas = await db.execute(
            select(models.Postulacion).where(
                (models.Postulacion.estudiante_id == postulacion.estudiante_id) &
                (models.Postulacion.id != postulacion_id) &
                (models.Postulacion.estado.in_(["enviada", "revision"]))
            )
        )
        for otra in otras_activas.scalars().all():
            otra.estado = "rechazada"
            
    await db.commit()
    return {"mensaje": f"Postulación actualizada a {datos.estado}"}

# PRIORIDAD 5: REGISTRO DE ALUMNO Y APROBACIÓN

class ActualizarRegistro(BaseModel):
    estado: str # aprobada | rechazada

@app.post("/registro/alumno", status_code=201)
async def registrar_alumno(
    nombre: str = Form(...),
    email: str = Form(...),
    matricula: str = Form(...),
    password: str = Form(...),
    carrera: str = Form(...),
    historial: UploadFile = File(...),
    db: AsyncSession = Depends(get_db)
):
    # Validar correo institucional
    if not email.endswith("@cua.uam.mx"):
        raise HTTPException(status_code=400, detail="Debe ser un correo institucional.")

    # Validar que la matrícula no exista ya como usuario
    resultado_usuario = await db.execute(select(models.Usuario).where(models.Usuario.matricula == matricula))
    if resultado_usuario.scalars().first():
        raise HTTPException(status_code=409, detail="La matrícula ya está registrada.")
        
    # Validar que no tenga una solicitud pendiente[cite: 1]
    resultado_solicitud = await db.execute(
        select(models.SolicitudRegistro).where(
            (models.SolicitudRegistro.matricula == matricula) & 
            (models.SolicitudRegistro.estado == "pendiente")
        )
    )
    if resultado_solicitud.scalars().first():
        raise HTTPException(status_code=409, detail="Ya tienes una solicitud en revisión.")

    # Crear la carpeta 'uploads' si no existe y guardar el PDF[cite: 1]
    os.makedirs("uploads", exist_ok=True)
    nombre_archivo = f"{matricula}_historial.pdf"
    ruta_guardado = f"uploads/{nombre_archivo}"
    
    with open(ruta_guardado, "wb") as buffer:
        shutil.copyfileobj(historial.file, buffer)

    # Crear la solicitud en la base de datos (NO crea el usuario todavía)[cite: 1]
    nueva_solicitud = models.SolicitudRegistro(
        nombre=nombre,
        email=email,
        matricula=matricula,
        password=password,
        carrera=carrera,
        historial_url=ruta_guardado,
        estado="pendiente"
    )
    db.add(nueva_solicitud)
    await db.commit()
    
    return {"mensaje": "Solicitud enviada", "estado": "pendiente"}

@app.get("/coordinacion/registros")
async def obtener_registros_pendientes(db: AsyncSession = Depends(get_db)):
    # Listar solicitudes pendientes para que coordinación las revise[cite: 1]
    resultado = await db.execute(
        select(models.SolicitudRegistro).where(models.SolicitudRegistro.estado == "pendiente")
    )
    return resultado.scalars().all()

@app.put("/coordinacion/registros/{solicitud_id}")
async def procesar_registro(solicitud_id: int, datos: ActualizarRegistro, db: AsyncSession = Depends(get_db)):
    # Buscar la solicitud[cite: 1]
    resultado = await db.execute(select(models.SolicitudRegistro).where(models.SolicitudRegistro.id == solicitud_id))
    solicitud = resultado.scalars().first()
    
    if not solicitud:
        raise HTTPException(status_code=404, detail="Solicitud no encontrada")
        
    solicitud.estado = datos.estado
    
    # Si la aprueban, creamos oficialmente al usuario copiando los datos[cite: 1]
    if datos.estado == "aprobada":
        nuevo_usuario = models.Usuario(
            nombre=solicitud.nombre,
            email=solicitud.email,
            matricula=solicitud.matricula,
            password=solicitud.password,
            carrera=solicitud.carrera,
            rol="estudiante",
            activo=True # El usuario nace activo[cite: 1]
        )
        db.add(nuevo_usuario)
        
    await db.commit()
    return {"mensaje": f"Solicitud {datos.estado} con éxito."}

# PRIORIDAD 6: CHAT EN TIEMPO REAL (WEBSOCKETS)

# 1. GESTOR DE CONEXIONES EN MEMORIA[cite: 1]
class ConnectionManager:
    def __init__(self):
        # Diccionario para guardar las conexiones activas: {usuario_id: websocket}[cite: 1]
        self.active_connections: dict[int, WebSocket] = {}

    async def connect(self, websocket: WebSocket, client_id: int):
        await websocket.accept()
        self.active_connections[client_id] = websocket

    def disconnect(self, client_id: int):
        if client_id in self.active_connections:
            del self.active_connections[client_id]

    async def send_personal_message(self, message: dict, client_id: int):
        # Envía el mensaje solo si el usuario receptor está conectado[cite: 1]
        if client_id in self.active_connections:
            await self.active_connections[client_id].send_json(message)

manager = ConnectionManager()

# 2. ENDPOINT: LISTA DE CONVERSACIONES PARA EL PANEL LATERAL[cite: 1]
@app.get("/chats/{usuario_id}")
async def obtener_chats_usuario(usuario_id: int, db: AsyncSession = Depends(get_db)):
    # Buscamos todos los mensajes donde el usuario participa
    query = select(models.Mensaje).where(
        (models.Mensaje.emisor_id == usuario_id) | (models.Mensaje.receptor_id == usuario_id)
    ).order_by(models.Mensaje.fecha.desc())
    
    resultado = await db.execute(query)
    mensajes = resultado.scalars().all()
    
    conversaciones = {}
    
    for msj in mensajes:
        # Determinar quién es la "otra persona" en el chat
        otro_id = msj.receptor_id if msj.emisor_id == usuario_id else msj.emisor_id
        
        # Agrupar por la combinación (otro_usuario, proyecto) para separar conversaciones[cite: 1]
        clave_chat = f"{otro_id}_{msj.proyecto_id}"
        
        if clave_chat not in conversaciones:
            # Consultar los datos del otro usuario y del proyecto para armar el JSON
            res_otro = await db.execute(select(models.Usuario).where(models.Usuario.id == otro_id))
            otro_usuario = res_otro.scalars().first()
            
            res_proyecto = await db.execute(select(models.Proyecto).where(models.Proyecto.id == msj.proyecto_id))
            proyecto = res_proyecto.scalars().first()
            
            if otro_usuario and proyecto:
                iniciales = "".join([n[0] for n in otro_usuario.nombre.split()[:2]]).upper()
                
                conversaciones[clave_chat] = {
                    "id": str(otro_id), # El frontend lo espera como string
                    "name": otro_usuario.nombre,
                    "initials": iniciales,
                    "role": "community" if otro_usuario.rol == "lider_comunitario" else "student" if otro_usuario.rol == "estudiante" else "coord",
                    "lastMessage": msj.contenido,
                    "lastTime": msj.fecha.strftime("%H:%M"),
                    "project": proyecto.titulo,
                    "unread": 0 # Aquí se podría contar con msj.leido == False
                }
                
    return list(conversaciones.values())

# 3. ENDPOINT: HISTORIAL DE UNA CONVERSACIÓN ESPECÍFICA[cite: 1]
@app.get("/mensajes")
async def obtener_historial(proyecto_id: int, usuario_a: int, usuario_b: int, db: AsyncSession = Depends(get_db)):
    query = select(models.Mensaje).where(
        (models.Mensaje.proyecto_id == proyecto_id) &
        (
            ((models.Mensaje.emisor_id == usuario_a) & (models.Mensaje.receptor_id == usuario_b)) |
            ((models.Mensaje.emisor_id == usuario_b) & (models.Mensaje.receptor_id == usuario_a))
        )
    ).order_by(models.Mensaje.fecha.asc()) # Orden cronológico[cite: 1]
    
    resultado = await db.execute(query)
    mensajes = resultado.scalars().all()
    
    return [
        {
            "id": m.id,
            "emisor_id": m.emisor_id,
            "receptor_id": m.receptor_id,
            "proyecto_id": m.proyecto_id,
            "contenido": m.contenido,
            "fecha": m.fecha.isoformat()
        } for m in mensajes
    ]

# 4. ENDPOINT: WEBSOCKET PARA EL INTERCAMBIO EN TIEMPO REAL[cite: 1]
@app.websocket("/ws/{usuario_id}")
async def websocket_endpoint(websocket: WebSocket, usuario_id: int, db: AsyncSession = Depends(get_db)):
    await manager.connect(websocket, usuario_id)
    try:
        while True:
            # Esperar a que el cliente envíe un JSON[cite: 1]
            data = await websocket.receive_json()
            
            # Guardar el mensaje en la base de datos[cite: 1]
            nuevo_mensaje = models.Mensaje(
                emisor_id=usuario_id,
                receptor_id=data["receptor_id"],
                proyecto_id=data["proyecto_id"],
                contenido=data["contenido"]
            )
            db.add(nuevo_mensaje)
            await db.commit()
            await db.refresh(nuevo_mensaje)
            
            # Construir el objeto de respuesta[cite: 1]
            msg_to_send = {
                "id": nuevo_mensaje.id,
                "emisor_id": nuevo_mensaje.emisor_id,
                "receptor_id": nuevo_mensaje.receptor_id,
                "proyecto_id": nuevo_mensaje.proyecto_id,
                "contenido": nuevo_mensaje.contenido,
                "fecha": nuevo_mensaje.fecha.isoformat()
            }
            
            # Reenviar al receptor (si está conectado)[cite: 1]
            await manager.send_personal_message(msg_to_send, data["receptor_id"])
            
            # Reenviar al emisor para que su propia pantalla actualice el mensaje enviado
            await manager.send_personal_message(msg_to_send, usuario_id)
            
    except WebSocketDisconnect:
        # Cuando el usuario cierra la pestaña o pierde conexión, se elimina del diccionario
        manager.disconnect(usuario_id)