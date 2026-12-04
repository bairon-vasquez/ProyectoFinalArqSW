"""Sesión y transacción sobre PostgreSQL con SQLAlchemy (ADR-006)."""

from types import TracebackType
from typing import Self

from sqlalchemy import Engine, create_engine
from sqlalchemy.orm import Session, sessionmaker

from nucleo.puertos.salida.repositorios import UnidadDeTrabajo


def crear_motor(url_base_datos: str) -> Engine:
    """Crea el motor de conexiones. La URL la entrega la raíz de composición."""
    return create_engine(url_base_datos)


def crear_fabrica_sesiones(motor: Engine) -> sessionmaker[Session]:
    return sessionmaker(bind=motor)


class UnidadDeTrabajoSQLAlchemy(UnidadDeTrabajo):
    """Cada bloque `with` abre una sesión propia. Lo que no se confirma se revierte al salir."""

    def __init__(self, fabrica_sesiones: sessionmaker[Session]) -> None:
        self._fabrica_sesiones = fabrica_sesiones
        self._sesion: Session | None = None

    @property
    def sesion(self) -> Session:
        """Sesión de la transacción abierta; la usan los repositorios de este adaptador."""
        if self._sesion is None:
            raise RuntimeError("La unidad de trabajo solo se usa dentro de un bloque with.")
        return self._sesion

    def __enter__(self) -> Self:
        self._sesion = self._fabrica_sesiones()
        return self

    def __exit__(
        self,
        tipo_excepcion: type[BaseException] | None,
        excepcion: BaseException | None,
        traza: TracebackType | None,
    ) -> None:
        try:
            self.sesion.rollback()
        finally:
            self.sesion.close()
            self._sesion = None

    def confirmar(self) -> None:
        self.sesion.commit()
