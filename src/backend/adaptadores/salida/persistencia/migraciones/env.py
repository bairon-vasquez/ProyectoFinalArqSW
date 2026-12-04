"""Entorno de Alembic: conecta las migraciones con la base de DATABASE_URL (ADR-006)."""

import os
from logging.config import fileConfig

from alembic import context
from sqlalchemy import create_engine, pool

from adaptadores.salida.persistencia.modelos import Base


def leer_url_base_datos() -> str:
    url = os.environ.get("DATABASE_URL")
    if not url:
        raise RuntimeError("Falta la variable de entorno DATABASE_URL (ver .env.example).")
    return url


def aplicar_migraciones() -> None:
    motor = create_engine(leer_url_base_datos(), poolclass=pool.NullPool)
    with motor.connect() as conexion:
        context.configure(connection=conexion, target_metadata=Base.metadata)
        with context.begin_transaction():
            context.run_migrations()


if context.config.config_file_name is not None:
    fileConfig(context.config.config_file_name)

aplicar_migraciones()
