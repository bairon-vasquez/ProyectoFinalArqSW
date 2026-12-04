"""Puertos de salida de persistencia (ADR-006).

Los repositorios (RepositorioEventos, RepositorioCompradores, RepositorioReservas y
RepositorioPagos) crecen con los métodos que agrega cada caso de uso. Sus implementaciones trabajan
dentro de la UnidadDeTrabajo abierta.
"""

from abc import ABC, abstractmethod
from types import TracebackType
from typing import Self

from nucleo.dominio.evento import Evento


class RepositorioEventos(ABC):
    """Eventos con sus localidades."""

    @abstractmethod
    def agregar(self, evento: Evento) -> Evento:
        """Guarda un evento nuevo con sus localidades y lo devuelve con sus identificadores."""


class UnidadDeTrabajo(ABC):
    """Frontera de una transacción: se abre con `with`, confirma con `confirmar()` y revierte
    si ocurre una excepción dentro del bloque."""

    @abstractmethod
    def __enter__(self) -> Self:
        """Abre la transacción y entrega la unidad de trabajo con sus repositorios."""

    @abstractmethod
    def __exit__(
        self,
        tipo_excepcion: type[BaseException] | None,
        excepcion: BaseException | None,
        traza: TracebackType | None,
    ) -> None:
        """Cierra la transacción y revierte los cambios no confirmados si hubo una excepción."""

    @abstractmethod
    def confirmar(self) -> None:
        """Confirma los cambios de la transacción."""
