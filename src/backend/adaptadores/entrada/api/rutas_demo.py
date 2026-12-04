"""Rutas exclusivas de la demostración (ADR-007): adelantan el RelojControlable.

Solo se registran con RELOJ=controlable; con RELOJ=sistema no existen.
"""

from datetime import datetime
from typing import Annotated

from fastapi import APIRouter, Body

from adaptadores.salida.reloj.reloj_controlable import RelojControlable

SEGUNDOS_MAXIMOS = 365 * 24 * 60 * 60  # un año por petición

Segundos = Annotated[int, Body(embed=True, ge=1, le=SEGUNDOS_MAXIMOS)]


def crear_rutas_demo(reloj: RelojControlable) -> APIRouter:
    rutas = APIRouter(prefix="/demo", tags=["demostración"])

    @rutas.post("/reloj/adelantar")
    def adelantar_reloj(segundos: Segundos) -> dict[str, datetime]:
        """Adelanta el reloj y devuelve su nueva hora."""
        reloj.adelantar(segundos)
        return {"ahora": reloj.ahora()}

    return rutas
