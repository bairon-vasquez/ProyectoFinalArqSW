"""Pasarela simulada A, elegida con PASARELA_PAGO=simulada_a (ADR-005)."""

import json
import logging
from pathlib import Path
from uuid import uuid4

from nucleo.dominio.pago import EstadoPago, ResultadoPago, SolicitudPago
from nucleo.puertos.salida.pasarela_pago import PasarelaPago

registro = logging.getLogger(__name__)


class PasarelaSimulada(PasarelaPago):
    """Cobro simulado: responde según el documento del comprador, sin datos del medio de pago.

    Un documento que no está en el archivo de respuestas se aprueba. Cada pasarela concreta
    define su nombre, el prefijo de sus referencias y su archivo de respuestas.
    """

    nombre: str
    prefijo: str
    archivo_respuestas: str

    def __init__(self, ruta_respuestas: Path | None = None) -> None:
        ruta = ruta_respuestas or Path(__file__).with_name(self.archivo_respuestas)
        self._respuestas = _leer_respuestas(ruta)
        registro.info("Pasarela activa: %s", self.nombre)

    def iniciar_pago(self, solicitud: SolicitudPago) -> ResultadoPago:
        estado, motivo = self._respuestas.get(solicitud.documento, (EstadoPago.APROBADO, None))
        return ResultadoPago(estado, f"{self.prefijo}-{uuid4().hex}", motivo)


def _leer_respuestas(ruta: Path) -> dict[str, tuple[EstadoPago, str | None]]:
    """Lee el archivo JSON documento -> {"estado": ..., "motivo": ...}."""
    datos: dict[str, dict[str, str]] = json.loads(ruta.read_text(encoding="utf-8"))
    return {
        documento: (EstadoPago(respuesta["estado"]), respuesta.get("motivo"))
        for documento, respuesta in datos.items()
    }


class PasarelaSimuladaA(PasarelaSimulada):
    nombre = "simulada_a"
    prefijo = "A"
    archivo_respuestas = "respuestas_a.json"
