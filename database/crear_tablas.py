from __future__ import annotations

from database.conexion import engine
from models import Base


def crear_tablas() -> None:
    """Crea en la base de datos todas las tablas definidas en los modelos."""
    Base.metadata.create_all(bind=engine)


if __name__ == "__main__":
    crear_tablas()
