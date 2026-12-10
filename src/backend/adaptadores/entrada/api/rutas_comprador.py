"""Rutas de la parte del comprador (ADR-002). Solo conocen puertos de entrada: arranque.py
entrega los servicios que los implementan.
"""

from typing import Any

from fastapi import APIRouter, status

from adaptadores.entrada.api.esquemas import (
    EsquemaError,
    EsquemaEstadoDeReserva,
    EsquemaEventoEnCartelera,
    EsquemaReservaCreada,
    EsquemaResultadoPagarReserva,
    EsquemaSolicitudEstadoReserva,
    EsquemaSolicitudPagarReserva,
    EsquemaSolicitudReserva,
)
from nucleo.puertos.entrada.consultar_cartelera import ConsultarCartelera
from nucleo.puertos.entrada.consultar_estado_reserva import ConsultarEstadoReserva
from nucleo.puertos.entrada.pagar_reserva import PagarReserva
from nucleo.puertos.entrada.reservar_boletas import ReservarBoletas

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


# Errores de la reserva para el contrato OpenAPI (plan de CU-06); los traduce errores.py.
ERRORES_DE_LA_RESERVA: dict[int | str, dict[str, Any]] = {
    404: {"model": EsquemaError, "description": "La localidad no existe."},
    409: {
        "model": EsquemaError,
        "description": "Evento no disponible, venta cerrada, máximo de boletas o cupo agotado.",
    },
    422: {
        "model": EsquemaError,
        "description": "La solicitud no es válida o la cantidad no está entre 1 y 4.",
    },
}


def crear_rutas_reserva(reservar_boletas: ReservarBoletas) -> APIRouter:
    rutas = APIRouter(tags=["comprador"])

    @rutas.post("/reservas", status_code=status.HTTP_201_CREATED, responses=ERRORES_DE_LA_RESERVA)
    def reservar(solicitud: EsquemaSolicitudReserva) -> EsquemaReservaCreada:
        """Reserva boletas durante 10 minutos; responde el monto y el vencimiento (CU-06).

        Si el SIA no responde no es un error: la reserva se crea con aviso de tarifa general.
        """
        reserva = reservar_boletas.reservar(solicitud.a_dto())
        return EsquemaReservaCreada.desde_dto(reserva)

    return rutas


def crear_rutas_cartelera(consultar_cartelera: ConsultarCartelera) -> APIRouter:
    rutas = APIRouter(tags=["comprador"])

    @rutas.get("/cartelera")
    def consultar() -> list[EsquemaEventoEnCartelera]:
        """Eventos publicados con la venta abierta y el cupo de cada localidad (CU-05).

        No pide identificarse; sin eventos responde una lista vacía.
        """
        return [EsquemaEventoEnCartelera.desde_dto(e) for e in consultar_cartelera.consultar()]

    return rutas


# Errores de la consulta para el contrato OpenAPI (plan de CU-11); los traduce errores.py.
ERRORES_DE_LA_CONSULTA: dict[int | str, dict[str, Any]] = {
    404: {
        "model": EsquemaError,
        "description": "No hay una reserva con ese número y ese documento.",
    },
    422: {"model": EsquemaError, "description": "Falta el número de la reserva o el documento."},
}


def crear_rutas_estado_reserva(consultar_estado: ConsultarEstadoReserva) -> APIRouter:
    rutas = APIRouter(tags=["comprador"])

    @rutas.post("/reservas/consulta", responses=ERRORES_DE_LA_CONSULTA)
    def consultar_estado_de_reserva(
        solicitud: EsquemaSolicitudEstadoReserva,
    ) -> EsquemaEstadoDeReserva:
        """Estado de una reserva y de su último pago (CU-11). Es POST para que el documento no
        quede en la dirección."""
        return EsquemaEstadoDeReserva.desde_dto(consultar_estado.consultar(solicitud.a_dto()))

    return rutas
