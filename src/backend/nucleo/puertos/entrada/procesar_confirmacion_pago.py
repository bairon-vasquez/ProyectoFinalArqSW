"""Puerto de entrada ProcesarConfirmacionPago (CU-10) y su DTO.

Lo implementa ServicioProcesarConfirmacionPago (nucleo/aplicacion/procesar_confirmacion_pago.py).
Lo usan la ruta de notificaciones de pago y PagarReserva (ADR-005).
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass

from nucleo.dominio.pago import EstadoPago, ResultadoPago


@dataclass(frozen=True)
class ResultadoConfirmacion:
    """Cómo quedó el pago después de procesar la respuesta de la pasarela.

    APROBADO sin motivo: la reserva quedó confirmada. APROBADO con motivo: no se confirmó y el
    reembolso falló (DT-01). REEMBOLSADO: se devolvió el dinero, por el motivo indicado.
    """

    reserva_id: int
    estado: EstadoPago
    referencia: str
    motivo: str | None = None


class ProcesarConfirmacionPago(ABC):
    """Aplica la respuesta posterior de la pasarela: confirma con boletas, rechaza o reembolsa.

    Repetir una llamada no tiene ningún efecto: devuelve cómo está el pago.
    """

    @abstractmethod
    def procesar_notificacion(self, resultado: ResultadoPago) -> ResultadoConfirmacion:
        """Procesa la notificación de un pago PENDIENTE, buscado por su referencia.

        Lanza PagoNoEncontrado si la referencia no es de ningún pago, y EmisionFallida si no se
        pueden guardar las boletas: no queda nada guardado y la notificación puede repetirse.
        """

    @abstractmethod
    def procesar_aprobacion_tardia(self, pago_id: int, referencia: str) -> ResultadoConfirmacion:
        """Procesa un APROBADO que CU-07 recibió con la reserva vencida o anulada, o desde la
        hora de inicio del evento.

        Solo actúa si el pago está INICIADO, o RECHAZADO por falta de respuesta (DT-02). La
        referencia llega aparte porque ese pago todavía no la tiene guardada.

        Lanza PagoNoEncontrado y EmisionFallida.
        """
