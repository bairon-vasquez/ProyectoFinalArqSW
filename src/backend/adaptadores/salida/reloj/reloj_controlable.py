"""Reloj de la demostración, elegido con RELOJ=controlable (ADR-007)."""

from datetime import datetime, timedelta

from adaptadores.salida.reloj import ZONA_HORARIA
from nucleo.puertos.salida.reloj import Reloj


class RelojControlable(Reloj):
    """Hora congelada: toma la hora al crearse y solo cambia con adelantar().

    Así los límites de EAC-04 son exactos (vigente en t0 + 9:59, vencida en t0 + 10:00).
    """

    def __init__(self) -> None:
        self._instante = datetime.now(ZONA_HORARIA)

    def ahora(self) -> datetime:
        return self._instante

    def adelantar(self, segundos: int) -> None:
        self._instante += timedelta(seconds=segundos)
