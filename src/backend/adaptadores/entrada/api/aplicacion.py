"""Aplicación FastAPI del adaptador de entrada (ADR-002).

No lee el entorno ni crea servicios: arranque.py le entrega lo que necesita.
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from adaptadores.entrada.api.errores import registrar_errores
from adaptadores.entrada.api.rutas_comprador import crear_rutas_comprador
from adaptadores.entrada.api.rutas_demo import crear_rutas_demo
from adaptadores.salida.reloj.reloj_controlable import RelojControlable
from nucleo.puertos.entrada.pagar_reserva import PagarReserva
from nucleo.puertos.entrada.reservar_boletas import ReservarBoletas


def crear_aplicacion(
    cors_origen: str,
    reloj_demo: RelojControlable | None = None,
    pagar_reserva: PagarReserva | None = None,
    reservar_boletas: ReservarBoletas | None = None,
) -> FastAPI:
    """Crea la API y permite las llamadas del navegador solo desde cors_origen.

    Las rutas de demostración solo se registran si se entrega reloj_demo (ADR-007), y la del
    pago si se entrega el servicio que implementa PagarReserva. El servicio de ReservarBoletas
    ya se recibe; su ruta la registra T-06-18.
    """
    aplicacion = FastAPI(title="Boletería de eventos culturales")
    registrar_errores(aplicacion)
    aplicacion.add_middleware(
        CORSMiddleware, allow_origins=[cors_origen], allow_methods=["*"], allow_headers=["*"]
    )
    if pagar_reserva is not None:
        aplicacion.include_router(crear_rutas_comprador(pagar_reserva))
    if reloj_demo is not None:
        aplicacion.include_router(crear_rutas_demo(reloj_demo))
    return aplicacion
