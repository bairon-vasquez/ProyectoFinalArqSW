"""Rutas de la parte de administración (ADR-002). Solo conocen puertos de entrada: arranque.py
entrega los servicios que los implementan.
"""

from typing import Any

from fastapi import APIRouter, status

from adaptadores.entrada.api.esquemas import (
    EsquemaError,
    EsquemaEventoRegistrado,
    EsquemaSolicitudEvento,
)
from nucleo.puertos.entrada.registrar_evento import RegistrarEvento

# Errores del registro para el contrato OpenAPI (plan de CU-01); los traduce errores.py.
ERRORES_DEL_REGISTRO: dict[int | str, dict[str, Any]] = {
    422: {
        "model": EsquemaError,
        "description": "La solicitud no es válida o el evento no cumple una regla.",
    },
}


def crear_rutas_admin(registrar_evento: RegistrarEvento) -> APIRouter:
    rutas = APIRouter(tags=["administración"])

    @rutas.post("/eventos", status_code=status.HTTP_201_CREATED, responses=ERRORES_DEL_REGISTRO)
    def registrar(solicitud: EsquemaSolicitudEvento) -> EsquemaEventoRegistrado:
        """Registra un evento en borrador con sus localidades (CU-01)."""
        evento = registrar_evento.registrar(solicitud.a_dto())
        return EsquemaEventoRegistrado.desde_dto(evento)

    return rutas
