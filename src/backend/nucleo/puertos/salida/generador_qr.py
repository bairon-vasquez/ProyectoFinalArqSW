"""Puerto de salida GeneradorQR (PA-09): la librería de QR vive en el adaptador."""

from abc import ABC, abstractmethod


class GeneradorQR(ABC):
    """Genera la imagen QR a partir del código de una boleta (RN-08)."""

    @abstractmethod
    def generar(self, codigo: str) -> bytes:
        """Devuelve la imagen QR del código, en formato PNG."""
