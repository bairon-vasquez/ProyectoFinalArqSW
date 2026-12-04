"""Reloj real, elegido con RELOJ=sistema (ADR-007)."""

from datetime import datetime

from adaptadores.salida.reloj import ZONA_HORARIA
from nucleo.puertos.salida.reloj import Reloj


class RelojSistema(Reloj):
    """Entrega la hora del sistema en America/Bogota."""

    def ahora(self) -> datetime:
        return datetime.now(ZONA_HORARIA)
