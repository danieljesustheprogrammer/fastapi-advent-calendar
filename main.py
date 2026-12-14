"""Calendario de adviento con FastAPI y SQLAlchemy.

Arranque (desde la raíz del proyecto):
    .\\.venv\\Scripts\\python.exe -m uvicorn main:app --reload

Rutas:
    GET  /                            Calendario del año actual.
    POST /puertas/{dia}/seleccionar   Marca una casilla como abierta.
    GET  /api/calendario              Estado en JSON.

El calendario solo se abre del 1 al 24 de diciembre. Fuera de esas fechas la
aplicación sigue respondiendo, pero no crea ni muestra casillas:
    - antes del 1 de diciembre: página de espera con cuenta atrás.
    - del 25 al 31 de diciembre: página de cierre.

Las casillas se crean una sola vez por año, al inicializar la base de datos: se
crean únicamente las que van desde el día actual hasta el 24, es decir, tantas
como días faltan para Navidad. Si la base de datos ya tiene casillas, no se
crean ni se eliminan: la página muestra siempre todas las que existen, aunque
pasen los días. Así, si al crearse faltaban 14 días, siempre aparecerán 14.
"""

from __future__ import annotations

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from core import asegurar_calendario, hoy_local
from database import SessionLocal
from database.crear_tablas import crear_tablas
from routers import calendario_router


@asynccontextmanager
async def lifespan(_: FastAPI):
    crear_tablas()
    with SessionLocal() as db:
        asegurar_calendario(db, hoy_local())
    yield


app = FastAPI(title="Calendario de Adviento", lifespan=lifespan)

app.mount("/static", StaticFiles(directory="static"), name="static")
app.include_router(calendario_router)


if __name__ == "__main__":
    import uvicorn

    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=True)
