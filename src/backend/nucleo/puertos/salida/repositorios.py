"""Puertos de salida de persistencia (ADR-006).

Por ahora solo UnidadDeTrabajo. Los repositorios (RepositorioEventos, RepositorioCompradores,
RepositorioReservas y RepositorioPagos) y sus métodos los agregan las tareas de cada caso de uso.
"""

from abc import ABC, abstractmethod
from types import TracebackType
from typing import Self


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
