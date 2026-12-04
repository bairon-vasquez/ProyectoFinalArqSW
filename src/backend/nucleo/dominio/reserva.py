"""Reserva de boletas (vista lógica; RN-04, RN-05, RN-09; plan de CU-06).

Boleta y EstadoBoleta llegan con CU-08 (emitir boletas).
"""

from dataclasses import dataclass
from datetime import datetime, timedelta
from enum import Enum

from nucleo.dominio.comprador import TipoPublico
from nucleo.dominio.excepciones import CantidadInvalida, ReservaYaPagada

DURACION_RESERVA = timedelta(minutes=10)
"""Plazo de una reserva (RN-05). Vencida en t0 + 10:00, límite inclusivo (P-06 de CU-06)."""

MINIMO_BOLETAS = 1
MAXIMO_BOLETAS = 4

PORCENTAJE_DESCUENTO: dict[TipoPublico, int] = {
    TipoPublico.ESTUDIANTE: 50,
    TipoPublico.AMBOS: 50,
    TipoPublico.EGRESADO: 30,
    TipoPublico.NINGUNO: 0,
}
"""Descuento por tipo de público (RN-09): si es ambos, el mayor (50 %)."""


class EstadoReserva(Enum):
    VIGENTE = "vigente"
    CONFIRMADA = "confirmada"
    VENCIDA = "vencida"
    ANULADA = "anulada"


@dataclass
class Reserva:
    """Aparta de 1 a 4 boletas de una localidad durante 10 minutos, con su monto calculado."""

    localidad_id: int
    documento: str
    cantidad: int
    creada_en: datetime
    vence_en: datetime
    tipo_publico: TipoPublico
    con_descuento: bool
    monto: int
    estado: EstadoReserva = EstadoReserva.VIGENTE
    id: int | None = None

    @classmethod
    def crear(
        cls,
        localidad_id: int,
        documento: str,
        cantidad: int,
        precio: int,
        tipo_publico: TipoPublico,
        ya_tiene_descuento: bool,
        ahora: datetime,
    ) -> "Reserva":
        """Crea la reserva VIGENTE. Lanza CantidadInvalida si no es de 1 a 4 boletas (RN-05)."""
        if not MINIMO_BOLETAS <= cantidad <= MAXIMO_BOLETAS:
            raise CantidadInvalida(
                f"Una reserva tiene de {MINIMO_BOLETAS} a {MAXIMO_BOLETAS} boletas; "
                f"se pidieron {cantidad}."
            )
        porcentaje = 0 if ya_tiene_descuento else PORCENTAJE_DESCUENTO[tipo_publico]
        return cls(
            localidad_id=localidad_id,
            documento=documento,
            cantidad=cantidad,
            creada_en=ahora,
            vence_en=ahora + DURACION_RESERVA,
            tipo_publico=tipo_publico,
            con_descuento=porcentaje > 0,
            monto=calcular_monto(precio, cantidad, porcentaje),
        )

    def esta_vigente(self, ahora: datetime) -> bool:
        """Vigente si no se ha confirmado ni anulado y no ha llegado `vence_en` (RN-05)."""
        return self.estado is EstadoReserva.VIGENTE and ahora < self.vence_en

    def confirmar(self) -> None:
        """Pasa a CONFIRMADA al aprobarse su pago (CU-07), también desde VENCIDA en la
        confirmación tardía con cupo (CU-10, RN-07). Lanza ReservaYaPagada si ya lo estaba."""
        if self.estado is EstadoReserva.CONFIRMADA:
            raise ReservaYaPagada("La reserva ya está pagada.")
        if self.estado is EstadoReserva.ANULADA:
            raise ValueError("Una reserva anulada no se confirma.")
        self.estado = EstadoReserva.CONFIRMADA


def calcular_monto(precio: int, cantidad: int, porcentaje_descuento: int) -> int:
    """Una boleta con descuento y las demás a precio completo (RN-09), en COP enteros (S-13)."""
    if porcentaje_descuento == 0:
        return precio * cantidad
    con_descuento = _redondear_al_peso(precio * (100 - porcentaje_descuento), 100)
    return con_descuento + precio * (cantidad - 1)


def _redondear_al_peso(numerador: int, denominador: int) -> int:
    """Redondea al peso con el medio peso hacia arriba (P-03 de CU-06), sin usar float."""
    cociente, resto = divmod(numerador, denominador)
    return cociente + 1 if resto * 2 >= denominador else cociente
