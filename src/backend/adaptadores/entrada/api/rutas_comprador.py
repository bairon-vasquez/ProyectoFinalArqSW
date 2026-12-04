"""Rutas de la parte del comprador (ADR-002). Solo conocen puertos de entrada: arranque.py
entrega los servicios que los implementan.
"""

from typing import Any

from fastapi import APIRouter

from adaptadores.entrada.api.esquemas import (
    EsquemaError,
    EsquemaResultadoPagarReserva,
    EsquemaSolicitudPagarReserva,
)
from nucleo.puertos.entrada.pagar_reserva import PagarReserva

# Errores del pago para el contrato OpenAPI (plan de CU-07); los traduce errores.py.
ERRORES_DEL_PAGO: dict[int | str, dict[str, Any]] = {
    404: {"model": EsquemaError, "description": "La reserva no existe."},
    409: {
        "model": EsquemaError,
        "description": "Reserva vencida o ya pagada, venta cerrada o pago en curso.",
    },
    422: {"model": EsquemaError, "description": "La solicitud no es válida."},
}


def crear_rutas_comprador(pagar_reserva: PagarReserva) -> APIRouter:
    rutas = APIRouter(tags=["comprador"])

    @rutas.post("/pagos", responses=ERRORES_DEL_PAGO)
    def pagar(solicitud: EsquemaSolicitudPagarReserva) -> EsquemaResultadoPagarReserva:
        """Paga una reserva. Un rechazo no es un error: responde 200 con estado rechazado."""
        resultado = pagar_reserva.pagar(solicitud.a_dto())
        return EsquemaResultadoPagarReserva.desde_dto(resultado)

    return rutas
