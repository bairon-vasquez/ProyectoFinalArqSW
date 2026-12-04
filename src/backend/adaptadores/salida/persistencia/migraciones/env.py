"""Entorno de Alembic: conecta las migraciones con la base de DATABASE_URL (ADR-006)."""

import os
from logging.config import fileConfig

from alembic import context
from sqlalchemy import create_engine, pool


def leer_url_base_datos() -> str:
    url = os.environ.get("DATABASE_URL")
    if not url:
        raise RuntimeError("Falta la variable de entorno DATABASE_URL (ver .env.example).")
    return url


def aplicar_migraciones() -> None:
    motor = create_engine(leer_url_base_datos(), poolclass=pool.NullPool)
    with motor.connect() as conexion:
        # Sin modelos todavia: no hay metadatos para la generacion automatica.
        context.configure(connection=conexion, target_metadata=None)
        with context.begin_transaction():
            context.run_migrations()


if context.config.config_file_name is not None:
    fileConfig(context.config.config_file_name)

aplicar_migraciones()
