"""Traducción explícita entre las entidades del dominio y los modelos de SQLAlchemy (ADR-006)."""

from adaptadores.salida.persistencia.modelos import (
    BoletaModelo,
    CompradorModelo,
    EventoModelo,
    LocalidadModelo,
    PagoModelo,
    ReservaModelo,
)
from nucleo.dominio.comprador import Comprador
from nucleo.dominio.evento import Evento, Localidad
from nucleo.dominio.pago import Pago
from nucleo.dominio.reserva import Boleta, Reserva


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


def comprador_a_modelo(comprador: Comprador) -> CompradorModelo:
    return CompradorModelo(
        documento=comprador.documento, correo=comprador.correo, celular=comprador.celular
    )


def comprador_a_dominio(modelo: CompradorModelo) -> Comprador:
    return Comprador(documento=modelo.documento, correo=modelo.correo, celular=modelo.celular)


def reserva_a_modelo(reserva: Reserva) -> ReservaModelo:
    """Una reserva sin id produce un modelo nuevo: la base le asigna el id al guardarla."""
    return ReservaModelo(
        id=reserva.id,
        localidad_id=reserva.localidad_id,
        documento=reserva.documento,
        cantidad=reserva.cantidad,
        creada_en=reserva.creada_en,
        vence_en=reserva.vence_en,
        tipo_publico=reserva.tipo_publico,
        con_descuento=reserva.con_descuento,
        monto=reserva.monto,
        estado=reserva.estado,
    )


def reserva_a_dominio(modelo: ReservaModelo) -> Reserva:
    return Reserva(
        id=modelo.id,
        localidad_id=modelo.localidad_id,
        documento=modelo.documento,
        cantidad=modelo.cantidad,
        creada_en=modelo.creada_en,
        vence_en=modelo.vence_en,
        tipo_publico=modelo.tipo_publico,
        con_descuento=modelo.con_descuento,
        monto=modelo.monto,
        estado=modelo.estado,
    )


def boleta_a_modelo(boleta: Boleta) -> BoletaModelo:
    """Una boleta sin id produce un modelo nuevo: la base le asigna el id al guardarla."""
    return BoletaModelo(
        id=boleta.id,
        reserva_id=boleta.reserva_id,
        codigo=boleta.codigo,
        estado=boleta.estado,
    )


def boleta_a_dominio(modelo: BoletaModelo) -> Boleta:
    return Boleta(
        id=modelo.id,
        reserva_id=modelo.reserva_id,
        codigo=modelo.codigo,
        estado=modelo.estado,
    )
