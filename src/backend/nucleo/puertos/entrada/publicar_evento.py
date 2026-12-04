"""Puerto de entrada PublicarEvento (CU-03) y sus DTO.

Lo implementa ServicioPublicarEvento (nucleo/aplicacion/publicar_evento.py) y lo usa la API.
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass
from datetime import date, time

from nucleo.dominio.evento import EstadoEvento
from nucleo.puertos.entrada.registrar_evento import LocalidadRegistrada


@dataclass(frozen=True)
class SolicitudPublicarEvento:
    evento_id: int


@dataclass(frozen=True)
class EventoPublicado:
    """El evento con su estado y sus localidades. También es cada elemento de la lista de
    borradores, con estado BORRADOR."""

    id: int | None
    nombre: str
    fecha: date
    hora_inicio: time
    lugar: str
    estado: EstadoEvento
    localidades: tuple[LocalidadRegistrada, ...]


class PublicarEvento(ABC):
    """Publica un evento en borrador y lista los borradores para elegir cuál publicar (P-01)."""

    @abstractmethod
    def publicar(self, solicitud: SolicitudPublicarEvento) -> EventoPublicado:
        """Lanza EventoNoEncontrado, EventoNoEnBorrador o EventoInvalido."""

    @abstractmethod
    def listar_borradores(self) -> tuple[EventoPublicado, ...]:
        """Eventos en BORRADOR; los publicados y cancelados no aparecen (CU03-E09)."""
