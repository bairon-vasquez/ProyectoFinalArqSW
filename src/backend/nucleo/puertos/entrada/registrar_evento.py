"""Puerto de entrada RegistrarEvento (CU-01) y sus DTO.

Lo implementa ServicioRegistrarEvento (nucleo/aplicacion/registrar_evento.py) y lo usa la API.
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass
from datetime import date, time

from nucleo.dominio.evento import EstadoEvento


@dataclass(frozen=True)
class DatosLocalidad:
    nombre: str
    aforo: int
    precio: int


@dataclass(frozen=True)
class SolicitudRegistrarEvento:
    nombre: str
    fecha: date
    hora_inicio: time
    lugar: str
    localidades: tuple[DatosLocalidad, ...]


@dataclass(frozen=True)
class LocalidadRegistrada:
    id: int | None
    nombre: str
    aforo: int
    precio: int


@dataclass(frozen=True)
class EventoRegistrado:
    """El evento guardado, con su identificador, su estado (BORRADOR) y sus localidades."""

    id: int | None
    nombre: str
    fecha: date
    hora_inicio: time
    lugar: str
    estado: EstadoEvento
    localidades: tuple[LocalidadRegistrada, ...]


class RegistrarEvento(ABC):
    """Registra un evento en borrador con sus localidades (RN-01, RN-02)."""

    @abstractmethod
    def registrar(self, solicitud: SolicitudRegistrarEvento) -> EventoRegistrado:
        """Lanza EventoInvalido si el registro no cumple una invariante."""
