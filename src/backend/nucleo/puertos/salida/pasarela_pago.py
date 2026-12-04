"""Puerto de salida PasarelaPago (ADR-005).

Por ahora solo iniciar_pago (CU-07). interpretar_notificacion y reembolsar los agregan las tareas
de CU-10 y CU-04.
"""

from abc import ABC, abstractmethod

from nucleo.dominio.pago import ResultadoPago, SolicitudPago


class PasarelaPago(ABC):
    """Cobra un pago en la pasarela configurada con PASARELA_PAGO."""

    @abstractmethod
    def iniciar_pago(self, solicitud: SolicitudPago) -> ResultadoPago:
        """Pide el cobro y devuelve el resultado: aprobado, rechazado o pendiente."""
