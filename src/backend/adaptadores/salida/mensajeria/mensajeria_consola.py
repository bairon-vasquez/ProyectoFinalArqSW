"""Mensajería por consola, elegida con MENSAJERIA=consola (ADR-005)."""

import logging

from nucleo.dominio.notificacion import Notificacion
from nucleo.puertos.salida.servicio_mensajeria import ServicioMensajeria

registro = logging.getLogger(__name__)


class MensajeriaConsola(ServicioMensajeria):
    """Envío simulado: muestra la notificación en el registro del backend, sin las imágenes."""

    def __init__(self) -> None:
        registro.info("Mensajería activa: consola")

    def enviar(self, notificacion: Notificacion) -> None:
        registro.info(
            "Notificación para %s (%s)\nAsunto: %s\n%s\nImágenes adjuntas: %d",
            notificacion.correo,
            notificacion.celular,
            notificacion.asunto,
            notificacion.cuerpo,
            len(notificacion.adjuntos),
        )
