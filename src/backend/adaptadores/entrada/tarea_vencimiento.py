"""Tarea periódica que dispara VencerReservas (CU-09; opción V3 del ADR-007).

El ritmo se mide en tiempo real; qué reservas vencieron lo decide el caso de uso con el Reloj.
"""

import asyncio
import logging
from collections.abc import AsyncIterator, Callable
from contextlib import AbstractAsyncContextManager, asynccontextmanager, suppress

from fastapi import FastAPI

from nucleo.puertos.entrada.vencer_reservas import VencerReservas

INTERVALO_SEGUNDOS = 30

registro = logging.getLogger(__name__)


async def repetir_vencimiento(
    vencer_reservas: VencerReservas, intervalo: float = INTERVALO_SEGUNDOS
) -> None:
    """Un ciclo cada `intervalo` segundos, en otro hilo para no bloquear la API. Si un ciclo
    falla, se registra y sigue con el siguiente."""
    while True:
        try:
            await asyncio.to_thread(vencer_reservas.vencer)
        except Exception:
            registro.exception("Falló un ciclo de vencimiento de reservas")
        await asyncio.sleep(intervalo)


def ciclo_de_vida(
    vencer_reservas: VencerReservas,
) -> Callable[[FastAPI], AbstractAsyncContextManager[None]]:
    """La tarea arranca y se detiene con la aplicación."""

    @asynccontextmanager
    async def durar(_: FastAPI) -> AsyncIterator[None]:
        tarea = asyncio.create_task(repetir_vencimiento(vencer_reservas))
        try:
            yield
        finally:
            tarea.cancel()
            with suppress(asyncio.CancelledError):
                await tarea

    return durar
