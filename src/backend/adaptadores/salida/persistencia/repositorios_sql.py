"""Repositorios sobre PostgreSQL (ADR-006). Trabajan dentro de la unidad de trabajo abierta:
no confirman ni revierten; eso lo decide el caso de uso.
"""

from datetime import datetime

from sqlalchemy import ColumnElement, and_, exists, func, or_, select
from sqlalchemy.dialects.postgresql import insert

from adaptadores.salida.persistencia.mapeadores import (
    comprador_a_dominio,
    evento_a_dominio,
    evento_a_modelo,
    reserva_a_dominio,
    reserva_a_modelo,
)
from adaptadores.salida.persistencia.modelos import (
    CompradorModelo,
    EventoModelo,
    LocalidadModelo,
    ReservaModelo,
)
from adaptadores.salida.persistencia.unidad_trabajo import UnidadDeTrabajoSQLAlchemy
from nucleo.dominio.comprador import Comprador
from nucleo.dominio.evento import Evento, Localidad
from nucleo.dominio.reserva import EstadoReserva, Reserva
from nucleo.puertos.salida.repositorios import (
    BoletasOcupadas,
    RepositorioCompradores,
    RepositorioEventos,
    RepositorioReservas,
)


class RepositorioEventosSQL(RepositorioEventos):
    """Eventos con sus localidades."""

    def __init__(self, unidad_de_trabajo: UnidadDeTrabajoSQLAlchemy) -> None:
        self._unidad_de_trabajo = unidad_de_trabajo

    def agregar(self, evento: Evento) -> Evento:
        modelo = evento_a_modelo(evento)
        sesion = self._unidad_de_trabajo.sesion
        sesion.add(modelo)
        sesion.flush()  # la base asigna los identificadores sin confirmar todavía
        return evento_a_dominio(modelo)

    def obtener_localidad_bloqueada(self, localidad_id: int) -> tuple[Evento, Localidad] | None:
        sesion = self._unidad_de_trabajo.sesion
        consulta = select(LocalidadModelo).where(LocalidadModelo.id == localidad_id)
        bloqueada = sesion.scalars(
            consulta.with_for_update().execution_options(populate_existing=True)
        ).one_or_none()
        if bloqueada is None:
            return None
        evento = evento_a_dominio(sesion.get_one(EventoModelo, bloqueada.evento_id))
        return evento, next(loc for loc in evento.localidades if loc.id == localidad_id)

    def obtener(self, evento_id: int) -> Evento | None:
        raise NotImplementedError("T-03-02")

    def actualizar(self, evento: Evento) -> None:
        raise NotImplementedError("T-03-02")

    def listar_borradores(self) -> list[Evento]:
        raise NotImplementedError("T-03-02")

    def listar_publicados(self) -> list[Evento]:
        raise NotImplementedError("T-05-04")


class RepositorioCompradoresSQL(RepositorioCompradores):
    """Compradores, identificados por documento (S-10)."""

    def __init__(self, unidad_de_trabajo: UnidadDeTrabajoSQLAlchemy) -> None:
        self._unidad_de_trabajo = unidad_de_trabajo

    def obtener_o_crear_bloqueado(self, documento: str, correo: str, celular: str) -> Comprador:
        sesion = self._unidad_de_trabajo.sesion
        contacto = {"correo": correo, "celular": celular}
        # Insertar o actualizar en una sola sentencia: dos solicitudes simultáneas de un
        # comprador nuevo no chocan por la clave (CU06-E14).
        sesion.execute(
            insert(CompradorModelo)
            .values(documento=documento, **contacto)
            .on_conflict_do_update(index_elements=[CompradorModelo.documento], set_=contacto)
        )
        consulta = select(CompradorModelo).where(CompradorModelo.documento == documento)
        bloqueado = sesion.scalars(
            consulta.with_for_update().execution_options(populate_existing=True)
        ).one()
        return comprador_a_dominio(bloqueado)


def _esta_vigente(ahora: datetime) -> ColumnElement[bool]:
    """Misma regla que Reserva.esta_vigente, con la hora recibida y no la de la base (ADR-007)."""
    return and_(ReservaModelo.estado == EstadoReserva.VIGENTE, ReservaModelo.vence_en > ahora)


def _esta_pagada() -> ColumnElement[bool]:
    return ReservaModelo.estado == EstadoReserva.CONFIRMADA


class RepositorioReservasSQL(RepositorioReservas):
    """Reservas de boletas. Los conteos no bloquean: antes se bloquean comprador y localidad."""

    def __init__(self, unidad_de_trabajo: UnidadDeTrabajoSQLAlchemy) -> None:
        self._unidad_de_trabajo = unidad_de_trabajo

    def contar_boletas_ocupadas(
        self, localidad_ids: list[int], ahora: datetime
    ) -> dict[int, BoletasOcupadas]:
        suma = func.sum(ReservaModelo.cantidad)
        consulta = (
            select(
                ReservaModelo.localidad_id,
                func.coalesce(suma.filter(_esta_pagada()), 0),
                func.coalesce(suma.filter(_esta_vigente(ahora)), 0),
            )
            .where(ReservaModelo.localidad_id.in_(localidad_ids))
            .group_by(ReservaModelo.localidad_id)
        )
        ocupadas = {localidad_id: BoletasOcupadas(0, 0) for localidad_id in localidad_ids}
        for localidad_id, pagadas, vigentes in self._unidad_de_trabajo.sesion.execute(consulta):
            ocupadas[localidad_id] = BoletasOcupadas(pagadas, vigentes)
        return ocupadas

    def contar_boletas_del_comprador(self, documento: str, evento_id: int, ahora: datetime) -> int:
        consulta = select(func.coalesce(func.sum(ReservaModelo.cantidad), 0)).where(
            *self._del_comprador_en_el_evento(documento, evento_id, ahora)
        )
        return self._unidad_de_trabajo.sesion.scalars(consulta).one()

    def tiene_descuento_en_evento(self, documento: str, evento_id: int, ahora: datetime) -> bool:
        condiciones = self._del_comprador_en_el_evento(documento, evento_id, ahora)
        consulta = select(exists().where(*condiciones, ReservaModelo.con_descuento))
        return self._unidad_de_trabajo.sesion.scalars(consulta).one()

    def agregar(self, reserva: Reserva) -> Reserva:
        modelo = reserva_a_modelo(reserva)
        sesion = self._unidad_de_trabajo.sesion
        sesion.add(modelo)
        sesion.flush()  # la base asigna el identificador sin confirmar todavía
        return reserva_a_dominio(modelo)

    def obtener_bloqueada(self, reserva_id: int) -> tuple[Reserva, Evento] | None:
        raise NotImplementedError("El bloqueo de la reserva lo implementa la tarea T-07-11")

    def actualizar(self, reserva: Reserva) -> None:
        raise NotImplementedError("La actualización de la reserva la implementa la tarea T-07-11")

    @staticmethod
    def _del_comprador_en_el_evento(
        documento: str, evento_id: int, ahora: datetime
    ) -> tuple[ColumnElement[bool], ...]:
        """Sus reservas vigentes o pagadas en cualquier localidad del evento (RN-04)."""
        localidades = select(LocalidadModelo.id).where(LocalidadModelo.evento_id == evento_id)
        return (
            ReservaModelo.documento == documento,
            ReservaModelo.localidad_id.in_(localidades),
            or_(_esta_pagada(), _esta_vigente(ahora)),
        )
