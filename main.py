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
