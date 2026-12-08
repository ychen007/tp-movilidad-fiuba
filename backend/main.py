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