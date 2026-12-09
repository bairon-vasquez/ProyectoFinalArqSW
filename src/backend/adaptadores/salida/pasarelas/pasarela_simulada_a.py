"""Pasarela simulada A, elegida con PASARELA_PAGO=simulada_a (ADR-005)."""

import json
import logging
from collections.abc import Mapping
from pathlib import Path
from uuid import uuid4

from nucleo.dominio.excepciones import NotificacionInvalida
from nucleo.dominio.pago import EstadoPago, ResultadoPago, ResultadoReembolso, SolicitudPago
from nucleo.puertos.salida.pasarela_pago import PasarelaPago

registro = logging.getLogger(__name__)


class PasarelaSimulada(PasarelaPago):
    """Cobro simulado: responde según el documento del comprador, sin datos del medio de pago.

    Un documento que no está en el archivo de respuestas se aprueba. Cada pasarela concreta
    define su nombre, el prefijo de sus referencias y su archivo de respuestas.

    La notificación simulada es {"referencia": ..., "estado": ..., "motivo": ...}, con motivo
    opcional. El reembolso siempre se aprueba (DT-01).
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

    def interpretar_notificacion(self, datos: Mapping[str, object]) -> ResultadoPago:
        referencia, estado, motivo = (datos.get(c) for c in ("referencia", "estado", "motivo"))
        if not isinstance(referencia, str) or not referencia:
            raise NotificacionInvalida("La notificación no trae la referencia del pago.")
        if motivo is not None and not isinstance(motivo, str):
            raise NotificacionInvalida("El motivo de la notificación debe ser un texto.")
        try:
            return ResultadoPago(EstadoPago(estado), referencia, motivo)
        except ValueError as error:  # estado desconocido o que una pasarela no responde
            raise NotificacionInvalida(
                "El estado de la notificación debe ser aprobado, rechazado o pendiente."
            ) from error

    def reembolsar(self, referencia: str, monto: int) -> ResultadoReembolso:
        registro.info("Reembolso aprobado: %s por %s COP", referencia, monto)
        return ResultadoReembolso(aprobado=True)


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
