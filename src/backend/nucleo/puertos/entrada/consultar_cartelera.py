"""Puerto de entrada ConsultarCartelera (CU-05) y sus DTO.

Lo implementa ServicioConsultarCartelera (nucleo/aplicacion/consultar_cartelera.py) y lo usa la
API. Es de solo lectura: no reserva ni bloquea cupo.
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass
from datetime import date, time


@dataclass(frozen=True)
class LocalidadEnCartelera:
    """El id lo usa el comprador para reservar en CU-06."""

    id: int
    nombre: str
    precio: int
    cupo_disponible: int


@dataclass(frozen=True)
class EventoEnCartelera:
    id: int
    nombre: str
    fecha: date
    hora_inicio: time
    lugar: str
    localidades: tuple[LocalidadEnCartelera, ...]


class ConsultarCartelera(ABC):
    """Eventos publicados con la venta abierta y el cupo de cada localidad (RN-02, RN-03)."""

    @abstractmethod
    def consultar(self) -> tuple[EventoEnCartelera, ...]:
        """Una cartelera vacía es una respuesta válida (CU05-E07). No requiere identificarse."""
