"""Puerto de entrada ConsultarEstadoReserva (CU-11) y sus DTO.

Lo implementa ServicioConsultarEstadoReserva (nucleo/aplicacion/consultar_estado_reserva.py) y lo
usa la API.
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass
from datetime import date, datetime, time

from nucleo.dominio.pago import EstadoPago
from nucleo.dominio.reserva import EstadoReserva


@dataclass(frozen=True)
class SolicitudEstadoReserva:
    """El comprador no tiene contraseña: busca con el número y su documento (D-01)."""

    reserva_id: int
    documento: str


@dataclass(frozen=True)
class UltimoPago:
    estado: EstadoPago
    referencia: str | None
    motivo: str | None


@dataclass(frozen=True)
class EstadoDeReserva:
    """`pago` es el intento más reciente, o None si todavía no hay ninguno (D-03)."""

    reserva_id: int
    evento: str
    fecha: date
    hora_inicio: time
    localidad: str
    cantidad: int
    monto: int
    estado: EstadoReserva
    vence_en: datetime
    pago: UltimoPago | None


class ConsultarEstadoReserva(ABC):
    """Muestra al comprador en qué van su reserva y su pago. Solo lee."""

    @abstractmethod
    def consultar(self, solicitud: SolicitudEstadoReserva) -> EstadoDeReserva:
        """Lanza ReservaNoEncontrada si no existe o si el documento no es el de la reserva."""
