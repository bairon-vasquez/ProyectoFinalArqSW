"""Rutas de la parte de administración (ADR-002). Solo conocen puertos de entrada: arranque.py
entrega los servicios que los implementan.
"""

import secrets
from typing import Annotated, Any, Literal

from fastapi import APIRouter, HTTPException, Path, Security, status
from fastapi.security import APIKeyHeader

from adaptadores.entrada.api.esquemas import (
    ENTERO_MAXIMO,
    EsquemaError,
    EsquemaEventoPublicado,
    EsquemaEventoRegistrado,
    EsquemaResumenCancelacion,
    EsquemaSolicitudEvento,
)
from nucleo.puertos.entrada.cancelar_evento import CancelarEvento, SolicitudCancelarEvento
from nucleo.puertos.entrada.editar_evento import EditarEvento
from nucleo.puertos.entrada.publicar_evento import PublicarEvento, SolicitudPublicarEvento
from nucleo.puertos.entrada.registrar_evento import RegistrarEvento

CABECERA_CLAVE = "X-Clave-Administracion"

ERRORES_DE_ACCESO: dict[int | str, dict[str, Any]] = {
    401: {
        "model": EsquemaError,
        "description": "La clave de administración falta o no es correcta.",
    },
}

# Errores del registro para el contrato OpenAPI (plan de CU-01); los traduce errores.py.
ERRORES_DEL_REGISTRO: dict[int | str, dict[str, Any]] = {
    422: {
        "model": EsquemaError,
        "description": "La solicitud no es válida o el evento no cumple una regla.",
    },
}

# Errores de la publicación para el contrato OpenAPI (plan de CU-03); los traduce errores.py.
ERRORES_DE_LA_PUBLICACION: dict[int | str, dict[str, Any]] = {
    404: {"model": EsquemaError, "description": "El evento no existe."},
    409: {"model": EsquemaError, "description": "El evento no está en borrador."},
    422: {
        "model": EsquemaError,
        "description": "La solicitud no es válida o la fecha y hora de inicio ya pasaron.",
    },
}
ERRORES_DE_LA_LISTA: dict[int | str, dict[str, Any]] = {
    422: {"model": EsquemaError, "description": "Falta estado=borrador o tiene otro valor."},
}

# Errores de la cancelación para el contrato OpenAPI (plan de CU-04); los traduce errores.py.
ERRORES_DE_LA_CANCELACION: dict[int | str, dict[str, Any]] = {
    404: {"model": EsquemaError, "description": "El evento no existe."},
    409: {"model": EsquemaError, "description": "El evento no está publicado."},
    422: {"model": EsquemaError, "description": "El identificador del evento no es válido."},
}


def crear_router_protegido(clave: str, *routers: APIRouter) -> APIRouter:
    """Agrupa los routers de administración y exige la clave en todas sus rutas (ADR-008)."""
    cabecera = APIKeyHeader(name=CABECERA_CLAVE, auto_error=False)
    esperada = clave.encode()

    def exigir_clave(recibida: Annotated[str | None, Security(cabecera)]) -> None:
        # compare_digest no termina antes por el primer carácter distinto.
        if recibida is None or not secrets.compare_digest(recibida.encode(), esperada):
            raise HTTPException(status.HTTP_401_UNAUTHORIZED)

    protegido = APIRouter(dependencies=[Security(exigir_clave)], responses=ERRORES_DE_ACCESO)
    for router in routers:
        protegido.include_router(router)
    return protegido


def crear_rutas_admin(registrar_evento: RegistrarEvento) -> APIRouter:
    rutas = APIRouter(tags=["administración"])

    @rutas.post("/eventos", status_code=status.HTTP_201_CREATED, responses=ERRORES_DEL_REGISTRO)
    def registrar(solicitud: EsquemaSolicitudEvento) -> EsquemaEventoRegistrado:
        """Registra un evento en borrador con sus localidades (CU-01)."""
        evento = registrar_evento.registrar(solicitud.a_dto())
        return EsquemaEventoRegistrado.desde_dto(evento)

    return rutas


def crear_rutas_publicacion(publicar_evento: PublicarEvento) -> APIRouter:
    rutas = APIRouter(tags=["administración"])

    @rutas.get("/eventos", responses=ERRORES_DE_LA_LISTA)
    def listar_borradores(estado: Literal["borrador"]) -> list[EsquemaEventoPublicado]:
        """Lista los eventos en borrador para elegir cuál publicar (CU-03). estado solo filtra
        la solicitud: es el único valor admitido."""
        borradores = publicar_evento.listar_borradores()
        return [EsquemaEventoPublicado.desde_dto(evento) for evento in borradores]

    @rutas.post("/eventos/{evento_id}/publicacion", responses=ERRORES_DE_LA_PUBLICACION)
    def publicar(
        evento_id: Annotated[int, Path(ge=1, le=ENTERO_MAXIMO)],
    ) -> EsquemaEventoPublicado:
        """Publica un evento en borrador (CU-03)."""
        evento = publicar_evento.publicar(SolicitudPublicarEvento(evento_id))
        return EsquemaEventoPublicado.desde_dto(evento)

    return rutas


def crear_rutas_cancelacion(cancelar_evento: CancelarEvento) -> APIRouter:
    rutas = APIRouter(tags=["administración"])

    @rutas.get("/eventos/publicados")
    def listar_publicados() -> list[EsquemaEventoPublicado]:
        """Lista los eventos publicados, incluidos los ya iniciados, para elegir cuál cancelar
        (CU-04)."""
        publicados = cancelar_evento.listar_publicados()
        return [EsquemaEventoPublicado.desde_dto(evento) for evento in publicados]

    @rutas.post("/eventos/{evento_id}/cancelacion", responses=ERRORES_DE_LA_CANCELACION)
    def cancelar(
        evento_id: Annotated[int, Path(ge=1, le=ENTERO_MAXIMO)],
    ) -> EsquemaResumenCancelacion:
        """Cancela un evento publicado, anula sus reservas, reembolsa y avisa (CU-04)."""
        resumen = cancelar_evento.cancelar(SolicitudCancelarEvento(evento_id))
        return EsquemaResumenCancelacion.desde_dto(resumen)

    return rutas


# Errores de la edición para el contrato OpenAPI (plan de CU-02); los traduce errores.py.
ERRORES_DE_LA_EDICION: dict[int | str, dict[str, Any]] = {
    404: {"model": EsquemaError, "description": "El evento no existe."},
    409: {"model": EsquemaError, "description": "El evento no está en borrador."},
    422: {
        "model": EsquemaError,
        "description": "La solicitud no es válida o el evento no cumple una regla.",
    },
}


def crear_rutas_edicion(editar_evento: EditarEvento) -> APIRouter:
    rutas = APIRouter(tags=["administración"])

    @rutas.put("/eventos/{evento_id}", responses=ERRORES_DE_LA_EDICION)
    def editar(
        evento_id: Annotated[int, Path(ge=1, le=ENTERO_MAXIMO)],
        solicitud: EsquemaSolicitudEvento,
    ) -> EsquemaEventoRegistrado:
        """Cambia los datos y las localidades de un evento en borrador (CU-02)."""
        evento = editar_evento.editar(solicitud.a_dto_edicion(evento_id))
        return EsquemaEventoRegistrado.desde_dto(evento)

    return rutas
