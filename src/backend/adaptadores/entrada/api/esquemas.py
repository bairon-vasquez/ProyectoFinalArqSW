"""Esquemas Pydantic de la API (ADR-002): el contrato HTTP, traducido a los DTO del núcleo."""

from typing import Self

from pydantic import BaseModel

from nucleo.dominio.pago import EstadoPago
from nucleo.puertos.entrada.pagar_reserva import ResultadoPagarReserva, SolicitudPagarReserva


class EsquemaError(BaseModel):
    """Forma de toda respuesta de error; la produce errores.py."""

    codigo: str
    mensaje: str


# --- CU-07 Pagar reserva ---


class EsquemaSolicitudPagarReserva(BaseModel):
    reserva_id: int

    def a_dto(self) -> SolicitudPagarReserva:
        return SolicitudPagarReserva(reserva_id=self.reserva_id)


class EsquemaResultadoPagarReserva(BaseModel):
    """Resultado del intento: aprobado, rechazado (con su motivo) o pendiente (RN-06)."""

    reserva_id: int
    estado: EstadoPago
    referencia: str | None
    motivo: str | None

    @classmethod
    def desde_dto(cls, resultado: ResultadoPagarReserva) -> Self:
        return cls(
            reserva_id=resultado.reserva_id,
            estado=resultado.estado,
            referencia=resultado.referencia,
            motivo=resultado.motivo,
        )
