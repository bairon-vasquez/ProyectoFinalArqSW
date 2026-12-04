"""Aplicación FastAPI del adaptador de entrada (ADR-002).

No lee el entorno ni crea servicios: arranque.py le entrega lo que necesita.
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from adaptadores.entrada.api.errores import registrar_errores


def crear_aplicacion(cors_origen: str) -> FastAPI:
    """Crea la API y permite las llamadas del navegador solo desde cors_origen."""
    aplicacion = FastAPI(title="Boletería de eventos culturales")
    registrar_errores(aplicacion)
    aplicacion.add_middleware(
        CORSMiddleware, allow_origins=[cors_origen], allow_methods=["*"], allow_headers=["*"]
    )
    return aplicacion
