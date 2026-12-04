"""Notificación que el núcleo entrega al puerto ServicioMensajeria (ADR-005)."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Notificacion:
    """Mensaje para el comprador: sus boletas con QR o un aviso de reembolso o cancelación.

    El adaptador de mensajería elegido decide si usa el correo o el celular (S-07).
    """

    correo: str
    celular: str
    asunto: str
    cuerpo: str
    adjuntos: tuple[bytes, ...] = ()
