"""Traducción explícita entre las entidades del dominio y los modelos de SQLAlchemy (ADR-006)."""

from adaptadores.salida.persistencia.modelos import EventoModelo, LocalidadModelo, PagoModelo
from nucleo.dominio.evento import Evento, Localidad
from nucleo.dominio.pago import Pago


def evento_a_modelo(evento: Evento) -> EventoModelo:
    """Un evento sin id produce un modelo nuevo, con sus localidades."""
    return EventoModelo(
        id=evento.id,
        nombre=evento.nombre,
        fecha=evento.fecha,
        hora_inicio=evento.hora_inicio,
        lugar=evento.lugar,
        estado=evento.estado,
        localidades=[localidad_a_modelo(localidad) for localidad in evento.localidades],
    )


def evento_a_dominio(modelo: EventoModelo) -> Evento:
    return Evento(
        id=modelo.id,
        nombre=modelo.nombre,
        fecha=modelo.fecha,
        hora_inicio=modelo.hora_inicio,
        lugar=modelo.lugar,
        estado=modelo.estado,
        localidades=[localidad_a_dominio(localidad) for localidad in modelo.localidades],
    )


def localidad_a_modelo(localidad: Localidad) -> LocalidadModelo:
    """El evento_id lo asigna la relación al guardar el evento."""
    return LocalidadModelo(
        id=localidad.id,
        nombre=localidad.nombre,
        aforo=localidad.aforo,
        precio=localidad.precio,
    )


def localidad_a_dominio(modelo: LocalidadModelo) -> Localidad:
    return Localidad(id=modelo.id, nombre=modelo.nombre, aforo=modelo.aforo, precio=modelo.precio)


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
