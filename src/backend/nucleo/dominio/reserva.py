"""Reserva de boletas y sus boletas emitidas (vista lógica; RN-04, RN-05, RN-08, RN-09; planes de
CU-06 y CU-08).
"""

import secrets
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

ALFABETO_CODIGO = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789"
"""Sin I, O, 0 ni 1, para no confundirlos al leer el código (D-01 de CU-08)."""

LONGITUD_CODIGO = 16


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

    def cumplio_su_plazo(self, ahora: datetime) -> bool:
        """Si ya llegó `vence_en`, sea cual sea el estado. Límite inclusivo (P-06 de CU-06)."""
        return ahora >= self.vence_en

    def vencer(self, ahora: datetime) -> None:
        """Pasa de VIGENTE a VENCIDA si cumplió su plazo (CU-09, RN-05). En otro caso no cambia."""
        if self.estado is EstadoReserva.VIGENTE and self.cumplio_su_plazo(ahora):
            self.estado = EstadoReserva.VENCIDA

    def confirmar(self) -> None:
        """Pasa a CONFIRMADA al aprobarse su pago (CU-07), también desde VENCIDA en la
        confirmación tardía con cupo (CU-10, RN-07). Lanza ReservaYaPagada si ya lo estaba."""
        if self.estado is EstadoReserva.CONFIRMADA:
            raise ReservaYaPagada("La reserva ya está pagada.")
        if self.estado is EstadoReserva.ANULADA:
            raise ValueError("Una reserva anulada no se confirma.")
        self.estado = EstadoReserva.CONFIRMADA

    def anular(self) -> None:
        """Pasa de VIGENTE a ANULADA porque se canceló el evento (CU-04, RN-10). Una reserva
        confirmada no se anula: se reembolsa su pago (D-03 de CU-04)."""
        if self.estado is not EstadoReserva.VIGENTE:
            raise ValueError(f"Una reserva {self.estado.value} no se anula.")
        self.estado = EstadoReserva.ANULADA


class EstadoBoleta(Enum):
    EMITIDA = "emitida"
    REEMBOLSADA = "reembolsada"


@dataclass
class Boleta:
    """Comprobante de un cupo pagado, con un código único, aleatorio y no consecutivo (RN-08)."""

    reserva_id: int
    codigo: str
    estado: EstadoBoleta = EstadoBoleta.EMITIDA
    id: int | None = None

    def reembolsar(self) -> None:
        """Pasa de EMITIDA a REEMBOLSADA cuando se devuelve su pago (CU-04, RN-10)."""
        if self.estado is not EstadoBoleta.EMITIDA:
            raise ValueError(f"Una boleta {self.estado.value} no se reembolsa.")
        self.estado = EstadoBoleta.REEMBOLSADA


def generar_codigo() -> str:
    """Código de boleta tomado de la fuente aleatoria segura del sistema (PA-09, EAC-07).

    No garantiza que sea único: de eso se encarga la base de datos (ADR-006).
    """
    return "".join(secrets.choice(ALFABETO_CODIGO) for _ in range(LONGITUD_CODIGO))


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
