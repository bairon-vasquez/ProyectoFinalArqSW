"""Traducción de errores a HTTP (estandares.md, sección 5): es el único lugar donde se hace.

Toda respuesta de error tiene la forma {"codigo": ..., "mensaje": ...} y no muestra trazas
ni detalles internos.
"""

import logging
from collections.abc import Awaitable, Callable, Mapping

from fastapi import FastAPI, Request, Response
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException

from nucleo.dominio.excepciones import (
    CantidadInvalida,
    CupoAgotado,
    EmisionFallida,
    ErrorDeDominio,
    EventoInvalido,
    EventoNoDisponible,
    EventoNoEnBorrador,
    EventoNoEncontrado,
    EventoNoPublicado,
    LimiteBoletasExcedido,
    LocalidadNoEncontrada,
    NotificacionInvalida,
    PagoNoEncontrado,
    PagoPendiente,
    ReservaNoEncontrada,
    ReservaVencida,
    ReservaYaPagada,
    VentaCerrada,
)

# Código HTTP de cada excepción de dominio; las que no estén aquí responden 400.
# Cada caso de uso agrega las suyas según la tabla de su plan.md (T-06-17, T-07-17).
CODIGOS_HTTP: dict[type[ErrorDeDominio], int] = {
    # CU-01 Registrar evento (422: propuesta de su plan.md, aprobada).
    EventoInvalido: 422,
    # CU-03 Publicar evento (su fecha ya pasada es el EventoInvalido de arriba).
    EventoNoEncontrado: 404,
    EventoNoEnBorrador: 409,
    # CU-06 Reservar boletas (VentaCerrada está abajo, compartida con CU-07).
    LocalidadNoEncontrada: 404,
    EventoNoDisponible: 409,
    CantidadInvalida: 422,
    LimiteBoletasExcedido: 409,
    CupoAgotado: 409,
    # CU-07 Pagar reserva (VentaCerrada es también la de CU-06).
    ReservaNoEncontrada: 404,
    ReservaVencida: 409,
    VentaCerrada: 409,
    PagoPendiente: 409,
    ReservaYaPagada: 409,
    # CU-08 Emitir boletas: el pago no se confirmó (D-07).
    EmisionFallida: 500,
    # CU-10 Procesar la confirmación de la pasarela (P-05).
    PagoNoEncontrado: 404,
    NotificacionInvalida: 422,
    # CU-04 Cancelar evento (EventoNoEncontrado y EventoNoDisponible ya están arriba).
    EventoNoPublicado: 409,
}
CODIGO_HTTP_POR_DEFECTO = 400

MENSAJE_DE_DOMINIO = "La operación no se pudo realizar."
ERRORES_HTTP: dict[int, tuple[str, str]] = {
    401: ("AccesoNoAutorizado", "La clave de administración falta o no es correcta."),
    404: ("RecursoNoEncontrado", "El recurso pedido no existe."),
    405: ("MetodoNoPermitido", "El método no está permitido en este recurso."),
}
ERROR_HTTP_GENERICO = ("ErrorDeSolicitud", "La solicitud no se pudo atender.")

registro = logging.getLogger(__name__)


def _responder(
    estado: int, codigo: str, mensaje: str, cabeceras: Mapping[str, str] | None = None
) -> JSONResponse:
    contenido = {"codigo": codigo, "mensaje": mensaje}
    return JSONResponse(contenido, status_code=estado, headers=cabeceras)


async def _traducir_error_de_dominio(_: Request, error: ErrorDeDominio) -> JSONResponse:
    estado = CODIGOS_HTTP.get(type(error), CODIGO_HTTP_POR_DEFECTO)
    return _responder(estado, type(error).__name__, str(error) or MENSAJE_DE_DOMINIO)


async def _traducir_error_de_formato(_: Request, error: RequestValidationError) -> JSONResponse:
    """Nombra los datos que fallan, sin repetir los valores recibidos."""
    datos = ", ".join(".".join(str(parte) for parte in e["loc"]) for e in error.errors())
    return _responder(422, "SolicitudInvalida", f"La solicitud no es válida. Revise: {datos}.")


async def _traducir_error_http(_: Request, error: HTTPException) -> JSONResponse:
    codigo, mensaje = ERRORES_HTTP.get(error.status_code, ERROR_HTTP_GENERICO)
    return _responder(error.status_code, codigo, mensaje, error.headers)


async def _ocultar_error_inesperado(
    peticion: Request, siguiente: Callable[[Request], Awaitable[Response]]
) -> Response:
    """La traza queda en el registro del servidor y nunca llega al cliente."""
    try:
        return await siguiente(peticion)
    except Exception:
        registro.exception("Error inesperado en %s %s", peticion.method, peticion.url.path)
        return _responder(500, "ErrorInterno", "Ocurrió un error interno. Intente de nuevo.")


def registrar_errores(aplicacion: FastAPI) -> None:
    """Debe llamarse antes de agregar CORS, para que el error 500 también lleve sus cabeceras."""
    aplicacion.exception_handler(ErrorDeDominio)(_traducir_error_de_dominio)
    aplicacion.exception_handler(RequestValidationError)(_traducir_error_de_formato)
    aplicacion.exception_handler(HTTPException)(_traducir_error_http)
    aplicacion.middleware("http")(_ocultar_error_inesperado)
