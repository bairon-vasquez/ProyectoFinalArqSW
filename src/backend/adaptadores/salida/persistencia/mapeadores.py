"""Traducción explícita entre las entidades del dominio y los modelos de SQLAlchemy (ADR-006)."""

from adaptadores.salida.persistencia.modelos import PagoModelo
from nucleo.dominio.pago import Pago


def pago_a_modelo(pago: Pago) -> PagoModelo:
    """Un pago sin id produce un modelo nuevo: la base le asigna el id al guardarlo."""
    return PagoModelo(
        id=pago.id,
        reserva_id=pago.reserva_id,
        monto=pago.monto,
        estado=pago.estado,
        referencia=pago.referencia,
        motivo=pago.motivo,
    )


def pago_a_dominio(modelo: PagoModelo) -> Pago:
    return Pago(
        id=modelo.id,
        reserva_id=modelo.reserva_id,
        monto=modelo.monto,
        estado=modelo.estado,
        referencia=modelo.referencia,
        motivo=modelo.motivo,
    )
