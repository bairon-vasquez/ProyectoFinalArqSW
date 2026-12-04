"""Puerto de entrada PagarReserva (CU-07) y sus DTO.

Lo implementa ServicioPagarReserva (nucleo/aplicacion/pagar_reserva.py) y lo usa la API.
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass

from nucleo.dominio.pago import EstadoPago


@dataclass(frozen=True)
class SolicitudPagarReserva:
    """El comprador pide pagar una reserva; no se autentica (RN-04)."""

    reserva_id: int


@dataclass(frozen=True)
class ResultadoPagarReserva:
    """Resultado del intento: aprobado, rechazado (con su motivo) o pendiente (RN-06)."""

    reserva_id: int
    estado: EstadoPago
    referencia: str | None = None
    motivo: str | None = None


class PagarReserva(ABC):
    """Paga una reserva vigente con la pasarela configurada."""

    @abstractmethod
    def pagar(self, solicitud: SolicitudPagarReserva) -> ResultadoPagarReserva:
        """Intenta el pago. Un rechazo no es un error: se devuelve con estado RECHAZADO.

        Lanza ReservaNoEncontrada, ReservaVencida, VentaCerrada, PagoPendiente o ReservaYaPagada.
        """
