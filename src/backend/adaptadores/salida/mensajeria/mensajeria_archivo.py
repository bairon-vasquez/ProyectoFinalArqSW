"""Mensajería a un archivo, elegida con MENSAJERIA=archivo (ADR-005)."""

import logging
from pathlib import Path
from uuid import uuid4

from nucleo.dominio.notificacion import Notificacion
from nucleo.puertos.salida.servicio_mensajeria import ServicioMensajeria

# Ruta fija en la raíz del repositorio, sin variable en el .env (D-10).
CARPETA_NOTIFICACIONES = Path(__file__).resolve().parents[5] / "notificaciones"

registro = logging.getLogger(__name__)


class MensajeriaArchivo(ServicioMensajeria):
    """Envío simulado: anota cada notificación en notificaciones.log y guarda sus adjuntos como
    PNG en adjuntos/ (D-11)."""

    def __init__(self, carpeta: Path = CARPETA_NOTIFICACIONES) -> None:
        self._carpeta = carpeta
        registro.info("Mensajería activa: archivo")

    def enviar(self, notificacion: Notificacion) -> None:
        nombres = self._guardar_adjuntos(notificacion.adjuntos)
        lineas = [
            f"Para: {notificacion.correo} ({notificacion.celular})",
            f"Asunto: {notificacion.asunto}",
            notificacion.cuerpo,
            f"Adjuntos: {', '.join(nombres) or 'ninguno'}",
        ]
        with (self._carpeta / "notificaciones.log").open("a", encoding="utf-8") as archivo:
            archivo.write("\n".join(lineas) + "\n\n")

    def _guardar_adjuntos(self, adjuntos: tuple[bytes, ...]) -> list[str]:
        """Devuelve las rutas relativas, en el mismo orden que los códigos (D-03)."""
        (self._carpeta / "adjuntos").mkdir(parents=True, exist_ok=True)
        nombres = []
        for imagen in adjuntos:
            nombre = f"adjuntos/{uuid4().hex}.png"
            (self._carpeta / nombre).write_bytes(imagen)
            nombres.append(nombre)
        return nombres
