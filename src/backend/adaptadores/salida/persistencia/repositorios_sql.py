"""Repositorios sobre PostgreSQL (ADR-006). Trabajan dentro de la unidad de trabajo abierta:
no confirman ni revierten; eso lo decide el caso de uso.
"""

from datetime import datetime

from sqlalchemy import ColumnElement, and_, exists, func, or_, select
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import selectinload

from adaptadores.salida.persistencia.mapeadores import (
    boleta_a_dominio,
    boleta_a_modelo,
    comprador_a_dominio,
    evento_a_dominio,
    evento_a_modelo,
    localidad_a_modelo,
    pago_a_dominio,
    pago_a_modelo,
    reserva_a_dominio,
    reserva_a_modelo,
)
from adaptadores.salida.persistencia.modelos import (
    BoletaModelo,
    CompradorModelo,
    EventoModelo,
    LocalidadModelo,
    PagoModelo,
    ReservaModelo,
)
from adaptadores.salida.persistencia.unidad_trabajo import UnidadDeTrabajoSQLAlchemy
from nucleo.dominio.comprador import Comprador
from nucleo.dominio.evento import EstadoEvento, Evento, Localidad
from nucleo.dominio.excepciones import CodigoRepetido, PagoPendiente
from nucleo.dominio.pago import ESTADOS_ACTIVOS, EstadoPago, Pago
from nucleo.dominio.reserva import Boleta, EstadoBoleta, EstadoReserva, Reserva
from nucleo.puertos.salida.repositorios import (
    BoletasOcupadas,
    RepositorioCompradores,
    RepositorioEventos,
    RepositorioPagos,
    RepositorioReservas,
)

INDICE_PAGO_ACTIVO = "uq_pago_activo_por_reserva"  # el de modelos.py y la migración 0003
RESTRICCION_CODIGO_BOLETA = "uq_boleta_codigo"  # la de modelos.py y la migración 0004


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

    def obtener_por_localidad(self, localidad_id: int) -> tuple[Evento, Localidad] | None:
        sesion = self._unidad_de_trabajo.sesion
        modelo = sesion.get(LocalidadModelo, localidad_id)
        if modelo is None:
            return None
        evento = evento_a_dominio(sesion.get_one(EventoModelo, modelo.evento_id))
        return evento, next(loc for loc in evento.localidades if loc.id == localidad_id)

    def obtener_bloqueado(self, evento_id: int) -> Evento | None:
        sesion = self._unidad_de_trabajo.sesion
        bloqueado = sesion.scalars(
            select(EventoModelo)
            .where(EventoModelo.id == evento_id)
            .with_for_update()
            .execution_options(populate_existing=True)
        ).one_or_none()
        if bloqueado is None:
            return None
        # En orden de identificador, para que dos transacciones no se crucen.
        sesion.scalars(
            select(LocalidadModelo)
            .where(LocalidadModelo.evento_id == evento_id)
            .order_by(LocalidadModelo.id)
            .with_for_update()
            .execution_options(populate_existing=True)
        ).all()
        return evento_a_dominio(bloqueado)

    def obtener(self, evento_id: int) -> Evento | None:
        modelo = self._unidad_de_trabajo.sesion.get(EventoModelo, evento_id)
        return None if modelo is None else evento_a_dominio(modelo)

    def actualizar(self, evento: Evento) -> None:
        """Solo cambia el estado: publicar no modifica los datos ni las localidades (RN-02)."""
        sesion = self._unidad_de_trabajo.sesion
        sesion.get_one(EventoModelo, evento.id).estado = evento.estado
        sesion.flush()

    def reemplazar(self, evento: Evento) -> Evento:
        sesion = self._unidad_de_trabajo.sesion
        modelo = sesion.get_one(EventoModelo, evento.id)
        modelo.nombre = evento.nombre
        modelo.fecha = evento.fecha
        modelo.hora_inicio = evento.hora_inicio
        modelo.lugar = evento.lugar
        # Primero se borran las anteriores: un nombre que se conserva chocaría con la
        # restricción de nombre único por evento.
        modelo.localidades.clear()
        sesion.flush()
        modelo.localidades.extend(localidad_a_modelo(loc) for loc in evento.localidades)
        sesion.flush()
        return evento_a_dominio(modelo)

    def listar_borradores(self) -> list[Evento]:
        """En el orden en que se registraron, con las localidades leídas en una sola consulta."""
        consulta = (
            select(EventoModelo)
            .where(EventoModelo.estado == EstadoEvento.BORRADOR)
            .order_by(EventoModelo.id)
            .options(selectinload(EventoModelo.localidades))
        )
        modelos = self._unidad_de_trabajo.sesion.scalars(consulta)
        return [evento_a_dominio(modelo) for modelo in modelos]

    def listar_publicados(self) -> list[Evento]:
        """Sin bloqueos. Las localidades de todos los eventos se leen en una sola consulta."""
        consulta = (
            select(EventoModelo)
            .where(EventoModelo.estado == EstadoEvento.PUBLICADO)
            .options(selectinload(EventoModelo.localidades))
        )
        modelos = self._unidad_de_trabajo.sesion.scalars(consulta)
        return [evento_a_dominio(modelo) for modelo in modelos]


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

    def obtener(self, documento: str) -> Comprador | None:
        modelo = self._unidad_de_trabajo.sesion.get(CompradorModelo, documento)
        return None if modelo is None else comprador_a_dominio(modelo)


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

    def obtener(self, reserva_id: int) -> Reserva | None:
        modelo = self._unidad_de_trabajo.sesion.get(ReservaModelo, reserva_id)
        return None if modelo is None else reserva_a_dominio(modelo)

    def obtener_bloqueada(self, reserva_id: int) -> tuple[Reserva, Evento] | None:
        sesion = self._unidad_de_trabajo.sesion
        consulta = select(ReservaModelo).where(ReservaModelo.id == reserva_id)
        bloqueada = sesion.scalars(
            consulta.with_for_update().execution_options(populate_existing=True)
        ).one_or_none()
        if bloqueada is None:
            return None
        evento = sesion.scalars(
            select(EventoModelo)
            .join(LocalidadModelo)
            .where(LocalidadModelo.id == bloqueada.localidad_id)
        ).one()
        return reserva_a_dominio(bloqueada), evento_a_dominio(evento)

    def actualizar(self, reserva: Reserva) -> None:
        """Solo cambia el estado: lo demás de una reserva no se modifica."""
        sesion = self._unidad_de_trabajo.sesion
        sesion.get_one(ReservaModelo, reserva.id).estado = reserva.estado
        sesion.flush()

    def listar_por_vencer(self, ahora: datetime) -> list[int]:
        tiene_pago_iniciado = exists().where(
            PagoModelo.reserva_id == ReservaModelo.id, PagoModelo.estado == EstadoPago.INICIADO
        )
        consulta = (
            select(ReservaModelo.id)
            .where(
                ReservaModelo.vence_en <= ahora,
                or_(
                    ReservaModelo.estado == EstadoReserva.VIGENTE,
                    and_(ReservaModelo.estado == EstadoReserva.ANULADA, tiene_pago_iniciado),
                ),
            )
            .order_by(ReservaModelo.id)
        )
        return list(self._unidad_de_trabajo.sesion.scalars(consulta))

    def agregar_boleta(self, boleta: Boleta) -> Boleta:
        modelo = boleta_a_modelo(boleta)
        sesion = self._unidad_de_trabajo.sesion
        try:
            # Punto de guardado: un código repetido solo revierte esta boleta (D-06).
            with sesion.begin_nested():
                sesion.add(modelo)
        except IntegrityError as error:
            if _restriccion_violada(error) != RESTRICCION_CODIGO_BOLETA:
                raise
            raise CodigoRepetido("El código de la boleta ya existe.") from error
        return boleta_a_dominio(modelo)

    def listar_boletas(self, reserva_id: int) -> list[Boleta]:
        consulta = (
            select(BoletaModelo)
            .where(BoletaModelo.reserva_id == reserva_id)
            .order_by(BoletaModelo.id)
        )
        modelos = self._unidad_de_trabajo.sesion.scalars(consulta)
        return [boleta_a_dominio(modelo) for modelo in modelos]

    def listar_del_evento_bloqueadas(self, evento_id: int) -> list[Reserva]:
        localidades = select(LocalidadModelo.id).where(LocalidadModelo.evento_id == evento_id)
        consulta = (
            select(ReservaModelo)
            .where(ReservaModelo.localidad_id.in_(localidades))
            .order_by(ReservaModelo.id)
            .with_for_update()
            .execution_options(populate_existing=True)
        )
        modelos = self._unidad_de_trabajo.sesion.scalars(consulta)
        return [reserva_a_dominio(modelo) for modelo in modelos]

    def reembolsar_boletas(self, reserva_id: int) -> None:
        sesion = self._unidad_de_trabajo.sesion
        consulta = select(BoletaModelo).where(
            BoletaModelo.reserva_id == reserva_id, BoletaModelo.estado == EstadoBoleta.EMITIDA
        )
        for modelo in sesion.scalars(consulta):
            boleta = boleta_a_dominio(modelo)
            boleta.reembolsar()
            modelo.estado = boleta.estado
        sesion.flush()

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


class RepositorioPagosSQL(RepositorioPagos):
    """Intentos de pago de las reservas (CU-07)."""

    def __init__(self, unidad_de_trabajo: UnidadDeTrabajoSQLAlchemy) -> None:
        self._unidad_de_trabajo = unidad_de_trabajo

    def tiene_pago_activo(self, reserva_id: int) -> bool:
        consulta = select(
            exists().where(
                PagoModelo.reserva_id == reserva_id, PagoModelo.estado.in_(ESTADOS_ACTIVOS)
            )
        )
        return self._unidad_de_trabajo.sesion.scalars(consulta).one()

    def agregar(self, pago: Pago) -> Pago:
        modelo = pago_a_modelo(pago)
        sesion = self._unidad_de_trabajo.sesion
        sesion.add(modelo)
        try:
            sesion.flush()  # aquí la base aplica el índice y asigna el identificador
        except IntegrityError as error:
            if _restriccion_violada(error) != INDICE_PAGO_ACTIVO:
                raise
            raise PagoPendiente(
                "La reserva tiene un pago en curso: espera su respuesta."
            ) from error
        return pago_a_dominio(modelo)

    def obtener(self, pago_id: int) -> Pago | None:
        modelo = self._unidad_de_trabajo.sesion.get(PagoModelo, pago_id)
        return None if modelo is None else pago_a_dominio(modelo)

    def obtener_ultimo(self, reserva_id: int) -> Pago | None:
        consulta = (
            select(PagoModelo)
            .where(PagoModelo.reserva_id == reserva_id)
            .order_by(PagoModelo.id.desc())
            .limit(1)
        )
        modelo = self._unidad_de_trabajo.sesion.scalars(consulta).one_or_none()
        return None if modelo is None else pago_a_dominio(modelo)

    def obtener_por_referencia(self, referencia: str) -> Pago | None:
        consulta = select(PagoModelo).where(PagoModelo.referencia == referencia)
        modelo = self._unidad_de_trabajo.sesion.scalars(consulta).one_or_none()
        return None if modelo is None else pago_a_dominio(modelo)

    def obtener_bloqueado(self, pago_id: int) -> Pago | None:
        consulta = select(PagoModelo).where(PagoModelo.id == pago_id)
        bloqueado = self._unidad_de_trabajo.sesion.scalars(
            consulta.with_for_update().execution_options(populate_existing=True)
        ).one_or_none()
        return None if bloqueado is None else pago_a_dominio(bloqueado)

    def obtener_iniciado_bloqueado(self, reserva_id: int) -> Pago | None:
        consulta = select(PagoModelo).where(
            PagoModelo.reserva_id == reserva_id, PagoModelo.estado == EstadoPago.INICIADO
        )
        bloqueado = self._unidad_de_trabajo.sesion.scalars(
            consulta.with_for_update().execution_options(populate_existing=True)
        ).one_or_none()
        return None if bloqueado is None else pago_a_dominio(bloqueado)

    def obtener_activo_bloqueado(self, reserva_id: int) -> Pago | None:
        consulta = select(PagoModelo).where(
            PagoModelo.reserva_id == reserva_id, PagoModelo.estado.in_(ESTADOS_ACTIVOS)
        )
        bloqueado = self._unidad_de_trabajo.sesion.scalars(
            consulta.with_for_update().execution_options(populate_existing=True)
        ).one_or_none()
        return None if bloqueado is None else pago_a_dominio(bloqueado)

    def actualizar(self, pago: Pago) -> None:
        sesion = self._unidad_de_trabajo.sesion
        modelo = sesion.get_one(PagoModelo, pago.id)
        modelo.estado = pago.estado
        modelo.referencia = pago.referencia
        modelo.motivo = pago.motivo
        sesion.flush()


def _restriccion_violada(error: IntegrityError) -> str | None:
    """Nombre de la restricción que rechazó la fila, según PostgreSQL."""
    diagnostico = getattr(error.orig, "diag", None)
    return getattr(diagnostico, "constraint_name", None)
