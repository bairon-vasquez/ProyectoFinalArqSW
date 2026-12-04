"""Puerto de salida ServicioMensajeria (ADR-005)."""

from abc import ABC, abstractmethod

from nucleo.dominio.notificacion import Notificacion


class ServicioMensajeria(ABC):
    """Envía notificaciones al comprador por el servicio de mensajería configurado."""

    @abstractmethod
    def enviar(self, notificacion: Notificacion) -> None:
        """Envía la notificación."""
