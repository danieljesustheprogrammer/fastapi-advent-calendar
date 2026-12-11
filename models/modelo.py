"""Modelos de SQLAlchemy del calendario de adviento."""

from __future__ import annotations

from datetime import datetime

from sqlalchemy import DateTime, String, UniqueConstraint
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


class Base(DeclarativeBase):
    pass


class Puerta(Base):
    __tablename__ = "puertas"
    __table_args__ = (UniqueConstraint("anio", "dia", name="uq_puertas_anio_dia"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    anio: Mapped[int] = mapped_column(index=True, nullable=False)
    dia: Mapped[int] = mapped_column(nullable=False)
    mensaje: Mapped[str] = mapped_column(String(300), nullable=False)
    seleccionado: Mapped[bool] = mapped_column(default=False, nullable=False)
    seleccionado_en: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), default=None)
