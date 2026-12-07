import os
import hashlib
import psycopg2
from psycopg2.extras import RealDictCursor
from fastapi import FastAPI, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware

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


def get_db_connection():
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