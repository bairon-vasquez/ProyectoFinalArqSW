"""Imagen QR con la librería qrcode (ADR-009). Es el único módulo que la importa."""

from io import BytesIO

import qrcode  # type: ignore[import-untyped]  # sin tipos publicados en la librería
from qrcode.image.pure import PyPNGImage  # type: ignore[import-untyped]

from nucleo.puertos.salida.generador_qr import GeneradorQR


class GeneradorQRImagen(GeneradorQR):
    """Genera en memoria el PNG del QR cuyo texto es exactamente el código."""

    def generar(self, codigo: str) -> bytes:
        salida = BytesIO()
        qrcode.make(codigo, image_factory=PyPNGImage).save(salida)
        return salida.getvalue()
