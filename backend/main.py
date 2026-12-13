import os
import hashlib
import psycopg2
from psycopg2.extras import RealDictCursor
from fastapi import FastAPI, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from typing import Optional
from pydantic import BaseModel

app = FastAPI(
    title="Movilidad Universitaria FIUBA - API",
    description="Es una API REST para poder compartir gente desde y hacia FIUBA de Paseo Colon",
    version="1.0.0"
)

@app.get("/", tags=["Sistema"])
def root():
    return {"mensaje": "La API Movilidad Universitaria FIUBA esta funcionando. Agregue un /docs al final de la URL para ver los endpoints"}

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "postgresql://fiuba_user:fiuba_password@localhost:5432/movilidad_fiuba"
)


def get_db():
    try:
        return psycopg2.connect(DATABASE_URL, cursor_factory=RealDictCursor)
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error de conexion con la base de datos: {str(e)}"
        )


def hash_password(password: str) -> str:
    return hashlib.sha256(password.encode("utf-8")).hexdigest()


def validar_email_fiuba(email: str):
    if not email.lower().strip().endswith("@fi.uba.ar"):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Solo se permiten correos tipo @fi.uba.ar (ej: pedro@fi.uba.ar)"
        )


@app.get("/api/health", tags=["Sistema"])
def health_check():
    return {"status": "ok", "servicio": "Movilidad Universitaria FIUBA API"}


class UsuarioRegistro(BaseModel):
    nombre: str
    apellido: str
    email: str
    password: str
    telefono: str
    padron: str
    rol_preferido: str = "pasajero"


class UsuarioLogin(BaseModel):
    email: str
    password: str


class UsuarioUpdate(BaseModel):
    nombre: str
    apellido: str
    telefono: str
    rol_preferido: str

class VehiculoCreate(BaseModel):
    conductor_id: int
    patente: str
    marca: str
    modelo: str
    color: str
    anio: int
    capacidad_pasajeros: int

class VehiculoUpdate(BaseModel):
    patente: str
    marca: str
    modelo: str
    color: str
    anio: int
    capacidad_pasajeros: int

class ViajeCreate(BaseModel):
    conductor_id: int
    vehiculo_id: int
    origen_descripcion: str
    origen_lat: float
    origen_lng: float
    fecha_hora_llegada: str
    asientos_disponibles: int
    precio_por_pasajero: float

class ViajeUpdate(BaseModel):
    origen_descripcion: str
    fecha_hora_llegada: str
    asientos_disponibles: int
    precio_por_pasajero: float

class SolicitudCreate(BaseModel):
    viaje_id: int
    pasajero_id: int
    punto_encuentro_desc: str
    punto_lat: float
    punto_lng: float
    mensaje_pasajero: Optional[str] = ""

class SolicitudUpdate(BaseModel):
    estado: Optional[str] = None
    punto_encuentro_desc: Optional[str] = None
    mensaje_pasajero: Optional[str] = None


@app.post("/api/usuarios/registro", status_code=201, tags=["Usuarios"])
def registrar_usuario(data: UsuarioRegistro):
    validar_email_fiuba(data.email)
    conn = get_db()
    cur = conn.cursor()
    try:
        cur.execute("""
            INSERT INTO usuarios (nombre, apellido, email, password_hash, telefono, padron, rol_preferido)
            VALUES (%s, %s, %s, %s, %s, %s, %s)
            RETURNING id, nombre, apellido, email, telefono, padron, rol_preferido;
        """, (
            data.nombre.strip(),
            data.apellido.strip(),
            data.email.lower().strip(),
            hash_password(data.password),
            data.telefono.strip(),
            data.padron.strip(),
            data.rol_preferido.strip()
        ))
        usuario = cur.fetchone()
        conn.commit()
        return usuario
    except psycopg2.errors.UniqueViolation:
        conn.rollback()
        raise HTTPException(status_code=400, detail="El email o padrón ya está registrado")
    except Exception as e:
        conn.rollback()
        raise HTTPException(status_code=400, detail=str(e))
    finally:
        cur.close()
        conn.close()


@app.post("/api/usuarios/login", tags=["Usuarios"])
def login_usuario(data: UsuarioLogin):
    validar_email_fiuba(data.email)
    conn = get_db()
    cur = conn.cursor()
    try:
        cur.execute("""
            SELECT id, nombre, apellido, email, password_hash, telefono, padron, rol_preferido
            FROM usuarios WHERE email = %s;
        """, (data.email.lower().strip(),))
        usuario = cur.fetchone()
        if not usuario:
            raise HTTPException(status_code=401, detail="Credenciales inválidas")

        if usuario["password_hash"] != hash_password(data.password) and usuario["password_hash"] != data.password:
            raise HTTPException(status_code=401, detail="Credenciales inválidas")

        del usuario["password_hash"]
        return usuario
    finally:
        cur.close()
        conn.close()


@app.get("/api/usuarios", tags=["Usuarios"])
def listar_usuarios():
    conn = get_db()
    cur = conn.cursor()
    try:
        cur.execute("SELECT id, nombre, apellido, email, telefono, padron, rol_preferido FROM usuarios ORDER BY id;")
        return cur.fetchall()
    finally:
        cur.close()
        conn.close()


@app.get("/api/usuarios/{id}", tags=["Usuarios"])
def obtener_usuario(id: int):
    conn = get_db()
    cur = conn.cursor()
    try:
        cur.execute("SELECT id, nombre, apellido, email, telefono, padron, rol_preferido FROM usuarios WHERE id = %s;", (id,))
        user = cur.fetchone()
        if not user:
            raise HTTPException(status_code=404, detail="Usuario no encontrado")
        return user
    finally:
        cur.close()
        conn.close()


@app.put("/api/usuarios/{id}", tags=["Usuarios"])
def actualizar_usuario(id: int, data: UsuarioUpdate):
    conn = get_db()
    cur = conn.cursor()
    try:
        cur.execute("""
            UPDATE usuarios SET nombre=%s, apellido=%s, telefono=%s, rol_preferido=%s
            WHERE id=%s RETURNING id, nombre, apellido, email, telefono, padron, rol_preferido;
        """, (data.nombre.strip(), data.apellido.strip(), data.telefono.strip(), data.rol_preferido.strip(), id))
        user = cur.fetchone()
        if not user:
            raise HTTPException(status_code=404, detail="Usuario no encontrado")
        conn.commit()
        return user
    finally:
        cur.close()
        conn.close()


@app.delete("/api/usuarios/{id}", tags=["Usuarios"])
def eliminar_usuario(id: int):
    conn = get_db()
    cur = conn.cursor()
    try:
        cur.execute("DELETE FROM usuarios WHERE id = %s RETURNING id;", (id,))
        if not cur.fetchone():
            raise HTTPException(status_code=404, detail="Usuario no encontrado")
        conn.commit()
        return {"mensaje": "Usuario eliminado"}
    finally:
        cur.close()
        conn.close()

@app.get("/api/vehiculos", tags=["Vehículos"])
def listar_vehiculos(conductor_id: Optional[int] = None):
    conn = get_db()
    cur = conn.cursor()
    try:
        if conductor_id:
            cur.execute("SELECT * FROM vehiculos WHERE conductor_id = %s ORDER BY id DESC;", (conductor_id,))
        else:
            cur.execute("SELECT * FROM vehiculos ORDER BY id DESC;")
        return cur.fetchall()
    finally:
        cur.close()
        conn.close()


@app.post("/api/vehiculos", status_code=201, tags=["Vehículos"])
def crear_vehiculo(data: VehiculoCreate):
    conn = get_db()
    cur = conn.cursor()
    try:
        cur.execute("""
            INSERT INTO vehiculos (conductor_id, patente, marca, modelo, color, anio, capacidad_pasajeros)
            VALUES (%s, %s, %s, %s, %s, %s, %s) RETURNING *;
        """, (
            data.conductor_id,
            data.patente.upper().strip(),
            data.marca.strip(),
            data.modelo.strip(),
            data.color.strip(),
            data.anio,
            data.capacidad_pasajeros
        ))
        nuevo = cur.fetchone()
        conn.commit()
        return nuevo
    except psycopg2.errors.UniqueViolation:
        conn.rollback()
        raise HTTPException(status_code=400, detail="Ya existe un vehículo registrado con esa patente")
    except psycopg2.errors.ForeignKeyViolation:
        conn.rollback()
        raise HTTPException(status_code=404, detail="El conductor indicado no existe")
    except Exception as e:
        conn.rollback()
        raise HTTPException(status_code=400, detail=str(e))
    finally:
        cur.close()
        conn.close()


@app.put("/api/vehiculos/{id}", tags=["Vehículos"])
def actualizar_vehiculo(id: int, data: VehiculoUpdate):
    conn = get_db()
    cur = conn.cursor()
    try:
        cur.execute("""
            UPDATE vehiculos SET patente=%s, marca=%s, modelo=%s, color=%s, anio=%s, capacidad_pasajeros=%s
            WHERE id=%s RETURNING *;
        """, (
            data.patente.upper().strip(),
            data.marca.strip(),
            data.modelo.strip(),
            data.color.strip(),
            data.anio,
            data.capacidad_pasajeros,
            id
        ))
        actualizado = cur.fetchone()
        if not actualizado:
            raise HTTPException(status_code=404, detail="Vehículo no encontrado")
        conn.commit()
        return actualizado
    except psycopg2.errors.UniqueViolation:
        conn.rollback()
        raise HTTPException(status_code=400, detail="Esa patente ya pertenece a otro vehículo")
    finally:
        cur.close()
        conn.close()


@app.delete("/api/vehiculos/{id}", tags=["Vehículos"])
def eliminar_vehiculo(id: int):
    conn = get_db()
    cur = conn.cursor()
    try:
        cur.execute("DELETE FROM vehiculos WHERE id = %s RETURNING id;", (id,))
        if not cur.fetchone():
            raise HTTPException(status_code=404, detail="Vehículo no encontrado")
        conn.commit()
        return {"mensaje": "Vehículo eliminado"}
    finally:
        cur.close()
        conn.close()

@app.get("/api/viajes")
def listar_viajes(conductor_id: Optional[int] = None):
    conn = get_db()
    cur = conn.cursor()
    query = """
        SELECT v.*, u.nombre || ' ' || u.apellido AS conductor_nombre, u.telefono AS conductor_telefono,
               veh.marca || ' ' || veh.modelo || ' (' || veh.color || ') - ' || veh.patente AS vehiculo_texto
        FROM viajes v
        JOIN usuarios u ON v.conductor_id = u.id
        JOIN vehiculos veh ON v.vehiculo_id = veh.id
    """
    if conductor_id:
        cur.execute(query + " WHERE v.conductor_id = %s ORDER BY v.fecha_hora_llegada ASC;", (conductor_id,))
    else:
        cur.execute(query + " ORDER BY v.fecha_hora_llegada ASC;")
    res = cur.fetchall()
    for r in res:
        r["fecha_hora_llegada"] = r["fecha_hora_llegada"].isoformat()
        r["origen_lat"] = float(r["origen_lat"])
        r["origen_lng"] = float(r["origen_lng"])
        r["precio_por_pasajero"] = float(r["precio_por_pasajero"])
    cur.close()
    conn.close()
    return res

@app.post("/api/viajes", status_code=201)
def crear_viaje(data: ViajeCreate):
    try:
        conn = get_db()
        cur = conn.cursor()
        cur.execute("""
            INSERT INTO viajes (conductor_id, vehiculo_id, origen_descripcion, origen_lat, origen_lng,
                                fecha_hora_llegada, asientos_disponibles, precio_por_pasajero)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s) RETURNING id;
        """, (data.conductor_id, data.vehiculo_id, data.origen_descripcion, data.origen_lat,
              data.origen_lng, data.fecha_hora_llegada, data.asientos_disponibles, data.precio_por_pasajero))
        nuevo_id = cur.fetchone()["id"]
        conn.commit()
        cur.close()
        conn.close()
        return {"id": nuevo_id, "mensaje": "Viaje publicado"}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.put("/api/viajes/{id}")
def actualizar_viaje(id: int, data: ViajeUpdate):
    conn = get_db()
    cur = conn.cursor()
    cur.execute("""
        UPDATE viajes SET origen_descripcion=%s, fecha_hora_llegada=%s,
                          asientos_disponibles=%s, precio_por_pasajero=%s
        WHERE id=%s RETURNING id;
    """, (data.origen_descripcion, data.fecha_hora_llegada, data.asientos_disponibles, data.precio_por_pasajero, id))
    conn.commit()
    cur.close()
    conn.close()
    return {"mensaje": "Viaje actualizado"}

@app.delete("/api/viajes/{id}")
def eliminar_viaje(id: int):
    conn = get_db()
    cur = conn.cursor()
    cur.execute("DELETE FROM viajes WHERE id = %s;", (id,))
    conn.commit()
    cur.close()
    conn.close()
    return {"mensaje": "Viaje eliminado"}
@app.get("/api/solicitudes")
def listar_solicitudes(viaje_id: Optional[int] = None, pasajero_id: Optional[int] = None):
    conn = get_db()
    cur = conn.cursor()
    base_q = """
        SELECT s.*, u.nombre || ' ' || u.apellido AS pasajero_nombre, u.telefono AS pasajero_telefono,
               v.origen_descripcion AS viaje_origen, v.fecha_hora_llegada
        FROM solicitudes s
        JOIN usuarios u ON s.pasajero_id = u.id
        JOIN viajes v ON s.viaje_id = v.id
    """
    if viaje_id:
        cur.execute(base_q + " WHERE s.viaje_id = %s ORDER BY s.fecha_creacion DESC;", (viaje_id,))
    elif pasajero_id:
        cur.execute(base_q + " WHERE s.pasajero_id = %s ORDER BY s.fecha_creacion DESC;", (pasajero_id,))
    else:
        cur.execute(base_q + " ORDER BY s.fecha_creacion DESC;")
    res = cur.fetchall()
    for r in res:
        r["fecha_creacion"] = r["fecha_creacion"].isoformat()
        r["fecha_hora_llegada"] = r["fecha_hora_llegada"].isoformat()
        r["punto_lat"] = float(r["punto_lat"])
        r["punto_lng"] = float(r["punto_lng"])
    cur.close()
    conn.close()
    return res

@app.post("/api/solicitudes", status_code=201)
def crear_solicitud(data: SolicitudCreate):
    try:
        conn = get_db()
        cur = conn.cursor()
        cur.execute("""
            INSERT INTO solicitudes (viaje_id, pasajero_id, punto_encuentro_desc, punto_lat, punto_lng, mensaje_pasajero)
            VALUES (%s, %s, %s, %s, %s, %s) RETURNING id;
        """, (data.viaje_id, data.pasajero_id, data.punto_encuentro_desc, data.punto_lat, data.punto_lng, data.mensaje_pasajero))
        nuevo_id = cur.fetchone()["id"]
        conn.commit()
        cur.close()
        conn.close()
        return {"id": nuevo_id, "mensaje": "Solicitud enviada"}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.put("/api/solicitudes/{id}")
def actualizar_solicitud(id: int, data: SolicitudUpdate):
    conn = get_db()
    cur = conn.cursor()
    if data.estado:
        cur.execute("SELECT viaje_id, estado FROM solicitudes WHERE id = %s;", (id,))
        sol = cur.fetchone()
        cur.execute("UPDATE solicitudes SET estado = %s WHERE id = %s;", (data.estado, id))
        if data.estado == "aceptada" and sol["estado"] != "aceptada":
            cur.execute("UPDATE viajes SET asientos_disponibles = GREATEST(asientos_disponibles - 1, 0) WHERE id = %s;", (sol["viaje_id"],))
    else:
        cur.execute("""
            UPDATE solicitudes SET punto_encuentro_desc = %s, mensaje_pasajero = %s
            WHERE id = %s;
        """, (data.punto_encuentro_desc, data.mensaje_pasajero or "", id))
    conn.commit()
    cur.close()
    conn.close()
    return {"mensaje": "Solicitud actualizada"}

@app.delete("/api/solicitudes/{id}")
def eliminar_solicitud(id: int):
    conn = get_db()
    cur = conn.cursor()
    cur.execute("DELETE FROM solicitudes WHERE id = %s;", (id,))
    conn.commit()
    cur.close()
    conn.close()
    return {"mensaje": "Solicitud eliminada"}
