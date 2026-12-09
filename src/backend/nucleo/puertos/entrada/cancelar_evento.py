"""Puerto de entrada CancelarEvento (CU-04) y sus DTO.

Lo implementa ServicioCancelarEvento (nucleo/aplicacion/cancelar_evento.py) y lo usa la API.
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass

from nucleo.dominio.evento import EstadoEvento
from nucleo.puertos.entrada.publicar_evento import EventoPublicado


@dataclass(frozen=True)
class SolicitudCancelarEvento:
    evento_id: int


@dataclass(frozen=True)
class Reembolso:
    """Reembolso pedido a la pasarela por un pago, por su monto total (D-04)."""

    documento: str
    monto: int
    referencia: str


@dataclass(frozen=True)
class ResumenCancelacion:
    """Lo que ve el organizador al terminar (D-12). Los reembolsos y avisos fallidos hay que
    atenderlos a mano. `avisos_fallidos` trae el documento de cada comprador sin avisar."""

    evento_id: int
    nombre: str
    estado: EstadoEvento
    reservas_anuladas: int
    reembolsos_hechos: tuple[Reembolso, ...]
    reembolsos_fallidos: tuple[Reembolso, ...]
    avisos_fallidos: tuple[str, ...]


class CancelarEvento(ABC):
    """Cancela un evento publicado y lista los publicados para elegir cuál cancelar (D-01)."""

    @abstractmethod
    def cancelar(self, solicitud: SolicitudCancelarEvento) -> ResumenCancelacion:
        """Lanza EventoNoEncontrado o EventoNoPublicado."""

    @abstractmethod
    def listar_publicados(self) -> tuple[EventoPublicado, ...]:
        """Eventos en PUBLICADO, incluidos los que ya iniciaron (D-01, D-02)."""
