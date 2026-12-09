"""Puerto de entrada VencerReservas (CU-09) y su DTO.

Lo implementa ServicioVencerReservas (nucleo/aplicacion/vencer_reservas.py) y lo usa la tarea
periódica.
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass


@dataclass(frozen=True)
class ResultadoVencimiento:
    """Lo que cambió en un ciclo."""

    reservas_vencidas: tuple[int, ...]
    pagos_sin_respuesta: tuple[int, ...]


class VencerReservas(ABC):
    """Vence las reservas sin pago confirmado que cumplieron su plazo (RN-05)."""

    @abstractmethod
    def vencer(self) -> ResultadoVencimiento:
        """Procesa las reservas que cumplieron su plazo según el Reloj."""
