"""Modelos de SQLAlchemy del adaptador de persistencia (ADR-006).

Por ahora solo la base declarativa; los modelos los agregan las tareas de cada caso de uso.
Las entidades del dominio no heredan de esta base: se traducen con mapeadores explícitos.
"""

from sqlalchemy.orm import DeclarativeBase


class Base(DeclarativeBase):
    """Base declarativa común de los modelos."""
