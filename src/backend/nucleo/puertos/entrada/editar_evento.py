"""Puerto de entrada EditarEvento (CU-02) y su DTO.

Lo implementa ServicioEditarEvento (nucleo/aplicacion/editar_evento.py) y lo usa la API.
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass
from datetime import date, time

from nucleo.puertos.entrada.registrar_evento import DatosLocalidad, EventoRegistrado


@dataclass(frozen=True)
class SolicitudEditarEvento:
    """El evento completo como debe quedar; las localidades reemplazan a las anteriores (D-03)."""

    evento_id: int
    nombre: str
    fecha: date
    hora_inicio: time
    lugar: str
    localidades: tuple[DatosLocalidad, ...]


class EditarEvento(ABC):
    """Cambia los datos y las localidades de un evento en borrador."""

    @abstractmethod
    def editar(self, solicitud: SolicitudEditarEvento) -> EventoRegistrado:
        """Lanza EventoNoEncontrado, EventoNoEnBorrador o EventoInvalido."""
