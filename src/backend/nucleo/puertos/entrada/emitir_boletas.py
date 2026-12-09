"""Puerto de entrada EmitirBoletas (CU-08).

Lo implementa ServicioEmitirBoletas (nucleo/aplicacion/emitir_boletas.py) y lo usa PagarReserva.
Sus dos métodos separan lo que va dentro de la transacción del pago de lo que va después de
confirmarla (ADR-006).
"""

from abc import ABC, abstractmethod

from nucleo.dominio.reserva import Reserva


class EmitirBoletas(ABC):
    """Emite una boleta por cada cupo pagado y las envía al comprador (RN-08)."""

    @abstractmethod
    def emitir(self, reserva: Reserva) -> None:
        """Guarda las boletas de la reserva dentro de la transacción ya abierta: no la abre ni la
        confirma.

        Lanza EmisionFallida si una boleta no se puede guardar.
        """

    @abstractmethod
    def enviar(self, reserva_id: int) -> None:
        """Envía las boletas y sus QR. Se llama después de confirmar el pago.

        Nunca lanza: un fallo se registra y no deshace el pago (D-08).
        """
