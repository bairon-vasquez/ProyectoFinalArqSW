"""Pago de una reserva y lo que se intercambia con la pasarela.

Vista lógica; RN-06, ADR-005 y ADR-006.
"""

from dataclasses import dataclass
from enum import Enum


class EstadoPago(Enum):
    """Estados que el núcleo guarda para cada intento de pago."""

    INICIADO = "iniciado"
    PENDIENTE = "pendiente"
    APROBADO = "aprobado"
    RECHAZADO = "rechazado"
    REEMBOLSADO = "reembolsado"


ESTADOS_ACTIVOS = frozenset({EstadoPago.INICIADO, EstadoPago.PENDIENTE, EstadoPago.APROBADO})
"""Un pago activo impide otro pago de la misma reserva (RN-06, ADR-006)."""

ESTADOS_DE_LA_PASARELA = frozenset(
    {EstadoPago.APROBADO, EstadoPago.RECHAZADO, EstadoPago.PENDIENTE}
)
"""Los únicos resultados que responde una pasarela (ADR-005)."""


MOTIVO_SIN_RESPUESTA = "sin respuesta de la pasarela"
"""Motivo del pago que sigue INICIADO cuando su reserva cumple el plazo (DT-02)."""


@dataclass(frozen=True)
class SolicitudPago:
    """Lo que el núcleo pide cobrar a la pasarela.

    El documento va porque las pasarelas simuladas responden según el comprador (ADR-005).
    """

    reserva_id: int
    documento: str
    monto: int


@dataclass(frozen=True)
class ResultadoPago:
    """Respuesta de la pasarela: estado, referencia del pago y motivo opcional (ADR-005)."""

    estado: EstadoPago
    referencia: str
    motivo: str | None = None

    def __post_init__(self) -> None:
        if self.estado not in ESTADOS_DE_LA_PASARELA:
            raise ValueError(f"Una pasarela no responde el estado {self.estado.name}")


@dataclass(frozen=True)
class ResultadoReembolso:
    """Respuesta de la pasarela a un reembolso: lo aprueba o lo rechaza con un motivo (DT-01)."""

    aprobado: bool
    motivo: str | None = None


@dataclass
class Pago:
    """Intento de pago de una reserva, con su resultado en la pasarela."""

    reserva_id: int
    monto: int
    estado: EstadoPago = EstadoPago.INICIADO
    referencia: str | None = None
    motivo: str | None = None
    id: int | None = None

    def esta_activo(self) -> bool:
        """Un pago iniciado, pendiente o aprobado está activo (RN-06)."""
        return self.estado in ESTADOS_ACTIVOS

    def rechazar_sin_respuesta(self) -> None:
        """Rechaza un pago INICIADO que nunca recibió resultado (DT-02)."""
        if self.estado is not EstadoPago.INICIADO:
            raise ValueError(f"Un pago {self.estado.name} sí tuvo respuesta.")
        self.estado, self.motivo = EstadoPago.RECHAZADO, MOTIVO_SIN_RESPUESTA

    def reembolsar(self) -> None:
        """Marca como devuelto un pago APROBADO, cuando la pasarela acepta el reembolso."""
        if self.estado is not EstadoPago.APROBADO:
            raise ValueError(f"Un pago {self.estado.name} no se puede reembolsar.")
        self.estado = EstadoPago.REEMBOLSADO
