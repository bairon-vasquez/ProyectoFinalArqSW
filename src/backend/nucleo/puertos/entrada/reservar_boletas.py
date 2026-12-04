"""Puerto de entrada ReservarBoletas (CU-06) y sus DTO.

Lo implementa ServicioReservarBoletas (nucleo/aplicacion/reservar_boletas.py) y lo usa la API.
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass
from datetime import datetime


@dataclass(frozen=True)
class SolicitudReserva:
    """El comprador se identifica con documento, correo y celular, sin contraseña (RN-04)."""

    localidad_id: int
    cantidad: int
    documento: str
    correo: str
    celular: str


@dataclass(frozen=True)
class ReservaCreada:
    """Lo que ve el comprador al reservar (spec de CU-06, flujo, paso 6)."""

    reserva_id: int | None
    localidad_id: int
    cantidad: int
    precio_unitario: int
    con_descuento: bool
    monto: int
    vence_en: datetime
    aviso_tarifa_general: bool
    """Verdadero si el SIA no respondió o no encontró el documento (S-05)."""


class ReservarBoletas(ABC):
    """Reserva de 1 a 4 boletas de una localidad durante 10 minutos."""

    @abstractmethod
    def reservar(self, solicitud: SolicitudReserva) -> ReservaCreada:
        """Que el SIA no responda no es un error: la reserva se crea con aviso de tarifa general.

        Lanza LocalidadNoEncontrada, EventoNoDisponible, VentaCerrada, CantidadInvalida,
        LimiteBoletasExcedido o CupoAgotado.
        """
