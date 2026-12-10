"""Aplicación FastAPI del adaptador de entrada (ADR-002).

No lee el entorno ni crea servicios: arranque.py le entrega lo que necesita.
"""

from fastapi import APIRouter, FastAPI
from fastapi.middleware.cors import CORSMiddleware

from adaptadores.entrada.api.errores import registrar_errores
from adaptadores.entrada.api.rutas_admin import (
    crear_router_protegido,
    crear_rutas_admin,
    crear_rutas_cancelacion,
    crear_rutas_edicion,
    crear_rutas_publicacion,
)
from adaptadores.entrada.api.rutas_comprador import (
    crear_rutas_cartelera,
    crear_rutas_comprador,
    crear_rutas_estado_reserva,
    crear_rutas_reserva,
)
from adaptadores.entrada.api.rutas_demo import crear_rutas_demo
from adaptadores.entrada.api.rutas_notificaciones_pago import crear_rutas_notificaciones_pago
from adaptadores.entrada.tarea_vencimiento import ciclo_de_vida
from adaptadores.salida.reloj.reloj_controlable import RelojControlable
from nucleo.puertos.entrada.cancelar_evento import CancelarEvento
from nucleo.puertos.entrada.consultar_cartelera import ConsultarCartelera
from nucleo.puertos.entrada.consultar_estado_reserva import ConsultarEstadoReserva
from nucleo.puertos.entrada.editar_evento import EditarEvento
from nucleo.puertos.entrada.pagar_reserva import PagarReserva
from nucleo.puertos.entrada.procesar_confirmacion_pago import ProcesarConfirmacionPago
from nucleo.puertos.entrada.publicar_evento import PublicarEvento
from nucleo.puertos.entrada.registrar_evento import RegistrarEvento
from nucleo.puertos.entrada.reservar_boletas import ReservarBoletas
from nucleo.puertos.entrada.vencer_reservas import VencerReservas
from nucleo.puertos.salida.pasarela_pago import PasarelaPago


def crear_aplicacion(
    cors_origen: str,
    reloj_demo: RelojControlable | None = None,
    pagar_reserva: PagarReserva | None = None,
    reservar_boletas: ReservarBoletas | None = None,
    registrar_evento: RegistrarEvento | None = None,
    consultar_cartelera: ConsultarCartelera | None = None,
    publicar_evento: PublicarEvento | None = None,
    vencer_reservas: VencerReservas | None = None,
    clave_administracion: str | None = None,
    procesar_confirmacion: ProcesarConfirmacionPago | None = None,
    pasarela_pago: PasarelaPago | None = None,
    cancelar_evento: CancelarEvento | None = None,
    consultar_estado: ConsultarEstadoReserva | None = None,
    editar_evento: EditarEvento | None = None,
) -> FastAPI:
    """Crea la API y permite las llamadas del navegador solo desde cors_origen.

    Las rutas de demostración solo se registran si se entrega reloj_demo (ADR-007), y las de la
    cartelera, el pago, la reserva y el registro, la publicación y la cancelación de eventos si se
    entrega el servicio que implementa su puerto. Las de administración exigen
    clave_administracion en la cabecera (ADR-008): sin ella la aplicación no se crea. Con
    vencer_reservas, la tarea periódica corre mientras la aplicación esté arriba. La ruta de
    notificaciones necesita procesar_confirmacion y la pasarela_pago que las interpreta.
    """
    aplicacion = FastAPI(
        title="Boletería de eventos culturales",
        lifespan=None if vencer_reservas is None else ciclo_de_vida(vencer_reservas),
    )
    registrar_errores(aplicacion)
    aplicacion.add_middleware(
        CORSMiddleware, allow_origins=[cors_origen], allow_methods=["*"], allow_headers=["*"]
    )
    administracion: list[APIRouter] = []
    if registrar_evento is not None:
        administracion.append(crear_rutas_admin(registrar_evento))
    if publicar_evento is not None:
        administracion.append(crear_rutas_publicacion(publicar_evento))
    if editar_evento is not None:
        administracion.append(crear_rutas_edicion(editar_evento))
    if cancelar_evento is not None:
        administracion.append(crear_rutas_cancelacion(cancelar_evento))
    if administracion:
        if not clave_administracion:
            raise ValueError("Las rutas de administración necesitan clave_administracion.")
        aplicacion.include_router(crear_router_protegido(clave_administracion, *administracion))
    if consultar_cartelera is not None:
        aplicacion.include_router(crear_rutas_cartelera(consultar_cartelera))
    if reservar_boletas is not None:
        aplicacion.include_router(crear_rutas_reserva(reservar_boletas))
    if consultar_estado is not None:
        aplicacion.include_router(crear_rutas_estado_reserva(consultar_estado))
    if pagar_reserva is not None:
        aplicacion.include_router(crear_rutas_comprador(pagar_reserva))
    if procesar_confirmacion is not None and pasarela_pago is not None:
        aplicacion.include_router(
            crear_rutas_notificaciones_pago(pasarela_pago, procesar_confirmacion)
        )
    if reloj_demo is not None:
        aplicacion.include_router(crear_rutas_demo(reloj_demo))
    return aplicacion
