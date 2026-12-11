"""Lógica principal del calendario de adviento."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from typing import Literal

from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from models import Puerta

FRASES: tuple[str, ...] = (
    "Diciembre empieza y la magia también.",
    "Una taza de chocolate y el mundo se detiene.",
    "Las luces del árbol guardan deseos.",
    "Canta bajito: nadie tiene que oírte.",
    "El mejor regalo cabe en un abrazo.",
    "Hoy vale la pena escribirle a alguien.",
    "Un calcetín junto a la chimenea nunca está de más.",
    "La nieve también sabe bailar.",
    "Enciende una vela y pide un deseo.",
    "Dos galletas: una para ti, otra para compartir.",
    "El invierno pide mantas y buenas historias.",
    "Camina despacio: las luces merecen mirarse.",
    "Un villancico desafinado sigue siendo alegría.",
    "Haz una lista de pequeñas cosas que te hacen feliz.",
    "La mitad de la Navidad es la espera.",
    "Regala tiempo: es lo único que no vuelve.",
    "Abraza fuerte, como si fuera diciembre.",
    "Las estrellas también se ponen de fiesta.",
    "Guarda un sitio en la mesa para quien falte.",
    "Un lazo rojo arregla casi cualquier cosa.",
    "Hoy toca recordar una Navidad de tu infancia.",
    "El frío hace que los abrazos sepan mejor.",
    "Escribe un deseo y déjalo volar.",
    "Mañana es Nochebuena: casi, casi.",
)

NUM_PUERTAS = len(FRASES)
MESES = (
    "enero", "febrero", "marzo", "abril", "mayo", "junio",
    "julio", "agosto", "septiembre", "octubre", "noviembre", "diciembre",
)

Estado = Literal["antes", "en_curso", "terminado"]


@dataclass(frozen=True, slots=True)
class Resumen:
    puertas: list[Puerta]
    anio: int
    estado: Estado
    abiertas: int
    total: int
    progreso: int
    dias_restantes: int
    dias_para_diciembre: int
    hoy: date
    sin_datos: bool


def hoy_local() -> date:
    return date.today()


def estado_calendario(hoy: date) -> Estado:
    """Indica en qué momento del año está el calendario."""
    if hoy.month < 12:
        return "antes"
    if hoy.day <= 24:
        return "en_curso"
    return "terminado"


def navidad_mas_cercana(hoy: date) -> date:
    navidad = date(hoy.year, 12, 25)
    return navidad if hoy <= navidad else date(hoy.year + 1, 12, 25)


def dias_hasta_navidad(hoy: date) -> int:
    """Días que faltan para Navidad. Fuera de temporada vale 0."""
    if estado_calendario(hoy) != "en_curso":
        return 0
    return (navidad_mas_cercana(hoy) - hoy).days


def dias_para_diciembre(hoy: date) -> int:
    """Días que faltan para el 1 de diciembre. Solo aplica en "antes"."""
    if estado_calendario(hoy) != "antes":
        return 0
    return (date(hoy.year, 12, 1) - hoy).days


def seleccionar_visibles(puertas: list[Puerta], hoy: date) -> list[Puerta]:
    """Deja a la vista solo las casillas de los días que faltan para Navidad.

    Del 1 al 24 de diciembre se muestran las casillas desde el día actual hasta
    el 24: si hoy es 10 de diciembre, aparecen 15 (10, 11, ..., 24).
    """
    return [p for p in puertas if p.dia >= hoy.day]


def construir_resumen(db: Session, hoy: date | None = None) -> Resumen:
    hoy = hoy or hoy_local()
    estado = estado_calendario(hoy)

    guardadas = list(db.scalars(
        select(Puerta).where(Puerta.anio == hoy.year).order_by(Puerta.dia)
    ))
    puertas = seleccionar_visibles(guardadas, hoy) if estado == "en_curso" else []
    abiertas = sum(1 for p in puertas if p.seleccionado)
    total = len(puertas)

    return Resumen(
        puertas=puertas,
        anio=hoy.year,
        estado=estado,
        abiertas=abiertas,
        total=total,
        progreso=round(abiertas * 100 / total) if total else 0,
        dias_restantes=dias_hasta_navidad(hoy),
        dias_para_diciembre=dias_para_diciembre(hoy),
        hoy=hoy,
        sin_datos=estado == "en_curso" and not guardadas,
    )


def asegurar_calendario(db: Session, hoy: date | None = None) -> None:
    """Crea las puertas restantes si es diciembre y el año aún no tiene ninguna.

    Solo se crean las puertas desde el día actual hasta el 24. Al ser un
    conjunto que solo se reduce con los días, las siguientes jornadas ya no
    necesitan insertar nada. Es idempotente.
    """
    hoy = hoy or hoy_local()
    if estado_calendario(hoy) != "en_curso":
        return

    existentes = db.scalar(
        select(func.count()).select_from(Puerta).where(Puerta.anio == hoy.year)
    )
    if existentes:
        return

    db.add_all(
        Puerta(anio=hoy.year, dia=dia, mensaje=FRASES[dia - 1])
        for dia in range(hoy.day, NUM_PUERTAS + 1)
    )
    try:
        db.commit()
    except IntegrityError:
        # Otra ejecución las creó al mismo tiempo: no hay nada que hacer.
        db.rollback()
