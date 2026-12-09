"""Servicio ServicioCancelarEvento (CU-04; plan de CU-04, Reglas del servicio)."""

import logging
from dataclasses import dataclass, field

from nucleo.dominio.comprador import Comprador
from nucleo.dominio.evento import Evento
from nucleo.dominio.excepciones import EventoNoEncontrado, PasarelaNoDisponible
from nucleo.dominio.pago import EstadoPago, Pago
from nucleo.dominio.reserva import EstadoReserva, Reserva
from nucleo.puertos.entrada.cancelar_evento import (
    CancelarEvento,
    Reembolso,
    ResumenCancelacion,
    SolicitudCancelarEvento,
)
from nucleo.puertos.entrada.publicar_evento import EventoPublicado
from nucleo.puertos.entrada.registrar_evento import LocalidadRegistrada
from nucleo.puertos.salida.pasarela_pago import PasarelaPago
from nucleo.puertos.salida.reloj import Reloj
from nucleo.puertos.salida.repositorios import (
    RepositorioCompradores,
    RepositorioEventos,
    RepositorioPagos,
    RepositorioReservas,
    UnidadDeTrabajo,
)

SIN_CONFIRMAR = frozenset({EstadoPago.INICIADO, EstadoPago.PENDIENTE})

registro = logging.getLogger(__name__)


@dataclass(frozen=True)
class _PorReembolsar:
    """Pago APROBADO de una reserva CONFIRMADA."""

    reserva_id: int
    pago_id: int
    documento: str
    referencia: str
    monto: int


@dataclass
class _Cancelacion:
    """Lo anotado en la primera transacción para hacer después, sin filas bloqueadas."""

    evento: Evento
    reservas_anuladas: int = 0
    por_reembolsar: list[_PorReembolsar] = field(default_factory=list)
    afectados: dict[str, Comprador] = field(default_factory=dict)
    con_pago_sin_confirmar: set[str] = field(default_factory=set)


class ServicioCancelarEvento(CancelarEvento):
    """Cancela en una transacción corta, con los bloqueos en el orden del ADR-006 (evento,
    localidad, reserva y pago). La pasarela y la mensajería se llaman después de confirmar."""

    def __init__(
        self,
        unidad_de_trabajo: UnidadDeTrabajo,
        eventos: RepositorioEventos,
        compradores: RepositorioCompradores,
        reservas: RepositorioReservas,
        pagos: RepositorioPagos,
        pasarela: PasarelaPago,
        reloj: Reloj,
    ) -> None:
        self._unidad_de_trabajo = unidad_de_trabajo
        self._eventos = eventos
        self._compradores = compradores
        self._reservas = reservas
        self._pagos = pagos
        self._pasarela = pasarela
        self._reloj = reloj

    def cancelar(self, solicitud: SolicitudCancelarEvento) -> ResumenCancelacion:
        cancelacion = self._cancelar_en_la_base(solicitud.evento_id)
        hechos, fallidos = self._reembolsar_todos(cancelacion.por_reembolsar)
        return ResumenCancelacion(
            evento_id=solicitud.evento_id,
            nombre=cancelacion.evento.nombre,
            estado=cancelacion.evento.estado,
            reservas_anuladas=cancelacion.reservas_anuladas,
            reembolsos_hechos=hechos,
            reembolsos_fallidos=fallidos,
            avisos_fallidos=(),
        )

    def listar_publicados(self) -> tuple[EventoPublicado, ...]:
        with self._unidad_de_trabajo:
            return tuple(_a_respuesta(evento) for evento in self._eventos.listar_publicados())

    def _cancelar_en_la_base(self, evento_id: int) -> _Cancelacion:
        """Transacción 1, sin llamadas externas."""
        with self._unidad_de_trabajo:
            evento = self._eventos.obtener_bloqueado(evento_id)
            if evento is None:
                raise EventoNoEncontrado(f"No existe el evento {evento_id}.")
            evento.cancelar()
            self._eventos.actualizar(evento)
            cancelacion = _Cancelacion(evento)
            for reserva in self._reservas.listar_del_evento_bloqueadas(evento_id):
                self._revisar(reserva, cancelacion)
            self._unidad_de_trabajo.confirmar()
        return cancelacion

    def _revisar(self, reserva: Reserva, cancelacion: _Cancelacion) -> None:
        """Anula la reserva si está vigente y anota su reembolso y su aviso (D-07)."""
        reserva_id = _id(reserva.id)
        pago = self._pagos.obtener_activo_bloqueado(reserva_id)
        confirmada = reserva.estado is EstadoReserva.CONFIRMADA
        vigente = reserva.esta_vigente(self._reloj.ahora())
        sin_confirmar = pago is not None and pago.estado in SIN_CONFIRMAR
        if vigente:
            reserva.anular()
            self._reservas.actualizar(reserva)
            cancelacion.reservas_anuladas += 1
        if confirmada and pago is not None and pago.estado is EstadoPago.APROBADO:
            cancelacion.por_reembolsar.append(_por_reembolsar(reserva, pago))
        if sin_confirmar:
            cancelacion.con_pago_sin_confirmar.add(reserva.documento)
        if vigente or confirmada or sin_confirmar:
            cancelacion.afectados[reserva.documento] = self._comprador(reserva.documento)

    def _reembolsar_todos(
        self, pendientes: list[_PorReembolsar]
    ) -> tuple[tuple[Reembolso, ...], tuple[Reembolso, ...]]:
        """Los hechos y los fallidos. Un fallo no detiene a los demás ni se reintenta (D-09,
        D-10, DT-01)."""
        hechos: list[Reembolso] = []
        fallidos: list[Reembolso] = []
        for pendiente in pendientes:
            reembolso = Reembolso(pendiente.documento, pendiente.monto, pendiente.referencia)
            if self._pedir_reembolso(pendiente.referencia, pendiente.monto):
                self._marcar_reembolsado(pendiente)
                hechos.append(reembolso)
            else:
                fallidos.append(reembolso)
        return tuple(hechos), tuple(fallidos)

    def _pedir_reembolso(self, referencia: str, monto: int) -> bool:
        try:
            resultado = self._pasarela.reembolsar(referencia, monto)
        except PasarelaNoDisponible:
            registro.exception("La pasarela no respondió al reembolso de %s.", referencia)
            return False
        if not resultado.aprobado:
            registro.error("Reembolso de %s rechazado: %s", referencia, resultado.motivo)
        return resultado.aprobado

    def _marcar_reembolsado(self, pendiente: _PorReembolsar) -> None:
        """Transacción corta por pago: bloquea la reserva y luego el pago (ADR-006)."""
        with self._unidad_de_trabajo:
            self._reservas.obtener_bloqueada(pendiente.reserva_id)
            pago = self._pagos.obtener_bloqueado(pendiente.pago_id)
            if pago is None:
                raise ValueError(f"No existe el pago {pendiente.pago_id}.")
            pago.reembolsar()
            self._pagos.actualizar(pago)
            self._reservas.reembolsar_boletas(pendiente.reserva_id)
            self._unidad_de_trabajo.confirmar()

    def _comprador(self, documento: str) -> Comprador:
        comprador = self._compradores.obtener(documento)
        if comprador is None:
            raise ValueError(f"No existe el comprador {documento}.")
        return comprador


def _por_reembolsar(reserva: Reserva, pago: Pago) -> _PorReembolsar:
    if pago.referencia is None:
        raise ValueError(f"El pago aprobado {pago.id} no tiene referencia.")
    return _PorReembolsar(
        _id(reserva.id), _id(pago.id), reserva.documento, pago.referencia, pago.monto
    )


def _a_respuesta(evento: Evento) -> EventoPublicado:
    return EventoPublicado(
        id=evento.id,
        nombre=evento.nombre,
        fecha=evento.fecha,
        hora_inicio=evento.hora_inicio,
        lugar=evento.lugar,
        estado=evento.estado,
        localidades=tuple(
            LocalidadRegistrada(loc.id, loc.nombre, loc.aforo, loc.precio)
            for loc in evento.localidades
        ),
    )


def _id(identificador: int | None) -> int:
    """Las entidades leídas por los repositorios siempre tienen id."""
    if identificador is None:
        raise ValueError("Entidad sin identificador: no viene del repositorio.")
    return identificador
