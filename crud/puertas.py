"""Operaciones sobre la tabla de puertas (acceso a datos)."""

from __future__ import annotations

from collections.abc import Iterable
from datetime import datetime, timezone

from sqlalchemy import func, select, update
from sqlalchemy.orm import Session

from models import Puerta


def contar_por_anio(db: Session, anio: int) -> int:
    """Número de casillas guardadas de un año."""
    return db.scalar(
        select(func.count()).select_from(Puerta).where(Puerta.anio == anio)
    ) or 0


def listar_por_anio(db: Session, anio: int) -> list[Puerta]:
    """Casillas de un año, ordenadas por día."""
    return list(
        db.scalars(
            select(Puerta).where(Puerta.anio == anio).order_by(Puerta.dia)
        )
    )


def crear_casillas(db: Session, anio: int, dias: Iterable[tuple[int, str]]) -> None:
    """Añade a la sesión las casillas indicadas, sin confirmar la transacción.

    Cada elemento es ``(dia, mensaje)``. El commit lo decide quien llama.
    """
    db.add_all(
        Puerta(anio=anio, dia=dia, mensaje=mensaje) for dia, mensaje in dias
    )


def existe(db: Session, anio: int, dia: int) -> bool:
    """Indica si la casilla del año y día indicados está guardada."""
    return db.scalar(
        select(Puerta.id).where(Puerta.anio == anio, Puerta.dia == dia)
    ) is not None


def abrir(db: Session, anio: int, dia: int, ahora: datetime | None = None) -> bool:
    """Abre la casilla si existe y todavía estaba cerrada.

    Es un UPDATE condicionado y atómico: si ya estaba abierta no cambia nada
    (no se sobrescribe ``seleccionado_en``). No hace commit; quien llama decide
    cuándo confirmar la transacción. Devuelve True solo si la abrió ahora.
    """
    resultado = db.execute(
        update(Puerta)
        .where(
            Puerta.anio == anio,
            Puerta.dia == dia,
            Puerta.seleccionado.is_(False),
        )
        .values(
            seleccionado=True,
            seleccionado_en=ahora or datetime.now(timezone.utc),
        )
    )
    return resultado.rowcount > 0
