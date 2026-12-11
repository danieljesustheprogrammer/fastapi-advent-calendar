"""Lógica principal del calendario de adviento."""

from .calendario import (
    FRASES,
    MESES,
    NUM_PUERTAS,
    Estado,
    Resumen,
    asegurar_calendario,
    construir_resumen,
    dias_hasta_navidad,
    dias_para_diciembre,
    estado_calendario,
    hoy_local,
    navidad_mas_cercana,
    seleccionar_visibles,
)

__all__ = [
    "FRASES",
    "MESES",
    "NUM_PUERTAS",
    "Estado",
    "Resumen",
    "asegurar_calendario",
    "construir_resumen",
    "dias_hasta_navidad",
    "dias_para_diciembre",
    "estado_calendario",
    "hoy_local",
    "navidad_mas_cercana",
    "seleccionar_visibles",
]
