"""Puerto de salida PasarelaPago (ADR-005).

iniciar_pago la usa CU-07; interpretar_notificacion, la ruta de notificaciones de CU-10; y
reembolsar, CU-10 y CU-04.
"""

from abc import ABC, abstractmethod
from collections.abc import Mapping

from nucleo.dominio.pago import ResultadoPago, ResultadoReembolso, SolicitudPago


class PasarelaPago(ABC):
    """Cobra y reembolsa en la pasarela configurada con PASARELA_PAGO."""

    @abstractmethod
    def iniciar_pago(self, solicitud: SolicitudPago) -> ResultadoPago:
        """Pide el cobro y devuelve el resultado: aprobado, rechazado o pendiente."""

    @abstractmethod
    def interpretar_notificacion(self, datos: Mapping[str, object]) -> ResultadoPago:
        """Traduce la notificación, en el formato de la pasarela, a un resultado.

        Lanza NotificacionInvalida si no tiene ese formato.
        """

    @abstractmethod
    def reembolsar(self, referencia: str, monto: int) -> ResultadoReembolso:
        """Devuelve el monto al medio de pago del cobro con esa referencia (RN-10, S-09).

        Un rechazo no es un error. Lanza PasarelaNoDisponible si la pasarela no responde.
        """
