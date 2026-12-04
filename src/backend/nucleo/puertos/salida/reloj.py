"""Puerto de salida Reloj (ADR-007): única fuente del tiempo para el núcleo."""

from abc import ABC, abstractmethod
from datetime import datetime


class Reloj(ABC):
    """Entrega el instante actual con zona horaria (America/Bogota, S-14)."""

    @abstractmethod
    def ahora(self) -> datetime:
        """Devuelve el instante actual, con zona horaria."""
