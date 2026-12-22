"""Endpoints HTTP del calendario de adviento."""

from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session

from core import (
    MESES,
    NUM_PUERTAS,
    asegurar_calendario,
    construir_resumen,
    estado_calendario,
    hoy_local,
)
from crud import puertas as crud_puertas
from database import get_db

router = APIRouter()
templates = Jinja2Templates(directory="templates")


def db_calendario(db: Session = Depends(get_db)) -> Session:
    """Crea las casillas del año solo si aún no existen."""
    asegurar_calendario(db)
    return db


@router.get("/", response_class=HTMLResponse)
def inicio(request: Request, db: Session = Depends(db_calendario)) -> HTMLResponse:
    resumen = construir_resumen(db)
    respuesta = templates.TemplateResponse(
        request,
        "calendario.html",
        {
            "r": resumen,
            "mes": MESES[resumen.hoy.month - 1],
        },
    )
    respuesta.headers["Cache-Control"] = "no-store"
    return respuesta


@router.post("/puertas/{dia}/seleccionar")
def seleccionar(dia: int, db: Session = Depends(db_calendario)) -> RedirectResponse:
    hoy = hoy_local()
    if estado_calendario(hoy) != "en_curso":
        raise HTTPException(status_code=403, detail="El calendario no está abierto.")

    if not 1 <= dia <= NUM_PUERTAS:
        raise HTTPException(status_code=404, detail="Esa casilla no existe.")

    # El UPDATE condicionado vive en el CRUD; aquí solo se traduce a HTTP.
    abierta_ahora = crud_puertas.abrir(db, hoy.year, dia)
    db.commit()

    if not abierta_ahora and not crud_puertas.existe(db, hoy.year, dia):
        raise HTTPException(status_code=404, detail="Esa casilla no existe.")

    return RedirectResponse(url="/", status_code=303)


@router.get("/api/calendario")
def api_calendario(db: Session = Depends(db_calendario)) -> dict:
    r = construir_resumen(db)
    return {
        "anio": r.anio,
        "hoy": r.hoy,
        "estado": r.estado,
        "dias_restantes": r.dias_restantes,
        "dias_para_diciembre": r.dias_para_diciembre,
        "casillas_abiertas": r.abiertas,
        "total": r.total,
        "puertas": [
            {
                "dia": p.dia,
                "seleccionado": p.seleccionado,
                "seleccionado_en": p.seleccionado_en,
                # El mensaje solo se expone cuando la casilla está abierta.
                "mensaje": p.mensaje if p.seleccionado else None,
            }
            for p in r.puertas
        ],
    }
