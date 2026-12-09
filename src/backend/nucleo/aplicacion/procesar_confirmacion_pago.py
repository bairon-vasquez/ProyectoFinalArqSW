"""Caso de uso CU-10: procesar la confirmación de la pasarela (plan de CU-10; ADR-005, ADR-006)."""

import logging
from collections.abc import Callable
from dataclasses import dataclass
from datetime import datetime

from nucleo.dominio.comprador import Comprador
from nucleo.dominio.evento import EstadoEvento, Evento, Localidad
from nucleo.dominio.excepciones import PagoNoEncontrado, PasarelaNoDisponible
from nucleo.dominio.notificacion import Notificacion
from nucleo.dominio.pago import MOTIVO_SIN_RESPUESTA, EstadoPago, Pago, ResultadoPago
from nucleo.dominio.reserva import MAXIMO_BOLETAS, EstadoReserva, Reserva
from nucleo.puertos.entrada.emitir_boletas import EmitirBoletas
from nucleo.puertos.entrada.procesar_confirmacion_pago import (
    ProcesarConfirmacionPago,
    ResultadoConfirmacion,
)
from nucleo.puertos.salida.pasarela_pago import PasarelaPago
from nucleo.puertos.salida.reloj import Reloj
from nucleo.puertos.salida.repositorios import (
    RepositorioCompradores,
    RepositorioEventos,
    RepositorioPagos,
    RepositorioReservas,
    UnidadDeTrabajo,
)
from nucleo.puertos.salida.servicio_mensajeria import ServicioMensajeria

EVENTO_CANCELADO = "el evento fue cancelado"
EVENTO_INICIADO = "la confirmación llegó desde la hora de inicio del evento"
LIMITE_SUPERADO = f"superarías el máximo de {MAXIMO_BOLETAS} boletas por evento"
SIN_CUPO = "la reserva venció y ya no hay cupo suficiente"
DESCUENTO_USADO = "la reserva venció y ya usaste el descuento en otra reserva del evento"

registro = logging.getLogger(__name__)


@dataclass(frozen=True)
class _Contexto:
    """Filas bloqueadas y datos con los que se decide y se avisa."""

    pago: Pago
    reserva: Reserva
    evento: Evento
    localidad: Localidad
    comprador: Comprador


class ServicioProcesarConfirmacionPago(ProcesarConfirmacionPago):
    """Decide con las filas bloqueadas en el orden del ADR-006 y llama a la pasarela y a la
    mensajería solo después de confirmar la transacción.

    `emitir_boletas` debe usar la misma unidad de trabajo que este servicio.
    """

    def __init__(
        self,
        unidad_de_trabajo: UnidadDeTrabajo,
        eventos: RepositorioEventos,
        compradores: RepositorioCompradores,
        reservas: RepositorioReservas,
        pagos: RepositorioPagos,
        pasarela: PasarelaPago,
        mensajeria: ServicioMensajeria,
        reloj: Reloj,
        emitir_boletas: EmitirBoletas,
    ) -> None:
        self._unidad_de_trabajo = unidad_de_trabajo
        self._eventos = eventos
        self._compradores = compradores
        self._reservas = reservas
        self._pagos = pagos
        self._pasarela = pasarela
        self._mensajeria = mensajeria
        self._reloj = reloj
        self._emitir_boletas = emitir_boletas

    def procesar_notificacion(self, resultado: ResultadoPago) -> ResultadoConfirmacion:
        with self._unidad_de_trabajo:
            pago = self._pagos.obtener_por_referencia(resultado.referencia)
        if pago is None:
            raise PagoNoEncontrado(f"No hay un pago con la referencia {resultado.referencia}.")
        sin_efecto = pago.estado is not EstadoPago.PENDIENTE
        if sin_efecto or resultado.estado is EstadoPago.PENDIENTE:
            return _resumen(pago, resultado.referencia)
        if resultado.estado is EstadoPago.RECHAZADO:
            return self._rechazar(pago, resultado)
        return self._aprobar(_id(pago.id), resultado.referencia, _esta_pendiente)

    def procesar_aprobacion_tardia(self, pago_id: int, referencia: str) -> ResultadoConfirmacion:
        return self._aprobar(pago_id, referencia, _espera_respuesta)

    def _rechazar(self, pago: Pago, resultado: ResultadoPago) -> ResultadoConfirmacion:
        aviso = None
        with self._unidad_de_trabajo:
            reserva, evento = self._bloquear_reserva(pago.reserva_id)
            bloqueado = self._bloquear_pago(_id(pago.id))
            if not _esta_pendiente(bloqueado):
                return _resumen(bloqueado, resultado.referencia)
            bloqueado.estado, bloqueado.motivo = EstadoPago.RECHAZADO, resultado.motivo
            self._pagos.actualizar(bloqueado)
            if reserva.esta_vigente(self._reloj.ahora()):  # P-01 y P-02
                comprador = self._comprador(reserva.documento)
                aviso = _aviso_de_rechazo(comprador, evento, resultado.motivo)
            self._unidad_de_trabajo.confirmar()
        if aviso is not None:
            self._avisar(aviso)
        return _resumen(bloqueado, resultado.referencia)

    def _aprobar(
        self, pago_id: int, referencia: str, se_puede_procesar: Callable[[Pago], bool]
    ) -> ResultadoConfirmacion:
        reserva_leida, comprador_leido = self._leer(pago_id)
        with self._unidad_de_trabajo:
            contexto = self._bloquear(pago_id, reserva_leida, comprador_leido)
            pago, reserva = contexto.pago, contexto.reserva
            if not se_puede_procesar(pago):
                return _resumen(pago, referencia)
            # La hora se pide con los bloqueos tomados: así ninguna reserva anterior pudo contar
            # este cupo como libre con una hora posterior a la que aquí se usa.
            motivo = self._motivo_de_reembolso(contexto, self._reloj.ahora())
            pago.estado, pago.referencia, pago.motivo = EstadoPago.APROBADO, referencia, motivo
            self._pagos.actualizar(pago)
            if motivo is None:
                reserva.confirmar()
                self._reservas.actualizar(reserva)
                self._emitir_boletas.emitir(reserva)  # si falla, se revierte todo (P-09)
            self._unidad_de_trabajo.confirmar()
        if motivo is None:
            self._emitir_boletas.enviar(_id(reserva.id))
            return _resumen(pago, referencia)
        return self._reembolsar(contexto, referencia)

    def _leer(self, pago_id: int) -> tuple[Reserva, Comprador]:
        """Sin bloqueos, para saber qué filas bloquear y en qué orden."""
        with self._unidad_de_trabajo:
            pago = self._pagos.obtener(pago_id)
            if pago is None:
                raise PagoNoEncontrado(f"No existe el pago {pago_id}.")
            reserva = self._reservas.obtener(pago.reserva_id)
            if reserva is None:
                raise ValueError(f"No existe la reserva del pago {pago_id}.")
            return reserva, self._comprador(reserva.documento)

    def _bloquear(self, pago_id: int, leida: Reserva, comprador: Comprador) -> _Contexto:
        """Comprador, localidad, reserva y pago, en ese orden (ADR-006)."""
        comprador = self._compradores.obtener_o_crear_bloqueado(
            comprador.documento, comprador.correo, comprador.celular
        )
        encontrada = self._eventos.obtener_localidad_bloqueada(leida.localidad_id)
        if encontrada is None:
            raise ValueError(f"No existe la localidad {leida.localidad_id}.")
        evento, localidad = encontrada
        reserva, _ = self._bloquear_reserva(_id(leida.id))
        return _Contexto(self._bloquear_pago(pago_id), reserva, evento, localidad, comprador)

    def _motivo_de_reembolso(self, contexto: _Contexto, ahora: datetime) -> str | None:
        """None si la reserva se puede confirmar (spec de CU-10, "Cómo se decide")."""
        reserva, evento = contexto.reserva, contexto.evento
        if reserva.estado is EstadoReserva.ANULADA or evento.estado is EstadoEvento.CANCELADO:
            return EVENTO_CANCELADO
        if ahora >= evento.inicio(ahora):
            return EVENTO_INICIADO
        if reserva.esta_vigente(ahora):
            return None  # ya cuenta en el límite, en el cupo y en el descuento
        return self._motivo_por_vencida(contexto, ahora)

    def _motivo_por_vencida(self, contexto: _Contexto, ahora: datetime) -> str | None:
        reserva, evento_id = contexto.reserva, _id(contexto.evento.id)
        del_comprador = self._reservas.contar_boletas_del_comprador(
            reserva.documento, evento_id, ahora
        )
        if del_comprador + reserva.cantidad > MAXIMO_BOLETAS:
            return LIMITE_SUPERADO
        localidad_id = _id(contexto.localidad.id)
        ocupadas = self._reservas.contar_boletas_ocupadas([localidad_id], ahora)[localidad_id]
        cupo = contexto.localidad.cupo_disponible(ocupadas.pagadas, ocupadas.en_reservas_vigentes)
        if reserva.cantidad > cupo:
            return SIN_CUPO
        if reserva.con_descuento and self._reservas.tiene_descuento_en_evento(
            reserva.documento, evento_id, ahora
        ):
            return DESCUENTO_USADO
        return None

    def _reembolsar(self, contexto: _Contexto, referencia: str) -> ResultadoConfirmacion:
        """El pago ya quedó APROBADO y confirmado: no hay filas bloqueadas al llamar a la
        pasarela. Un fallo no se reintenta (DT-01, P-06, P-07)."""
        pago = contexto.pago
        if not self._pedir_reembolso(referencia, pago.monto):
            self._avisar(_aviso_de_reembolso_fallido(contexto, referencia))
            return _resumen(pago, referencia)
        with self._unidad_de_trabajo:
            reembolsado = self._bloquear_pago(_id(pago.id))
            reembolsado.reembolsar()
            self._pagos.actualizar(reembolsado)
            self._unidad_de_trabajo.confirmar()
        self._avisar(_aviso_de_reembolso(contexto, referencia))
        return _resumen(reembolsado, referencia)

    def _pedir_reembolso(self, referencia: str, monto: int) -> bool:
        try:
            resultado = self._pasarela.reembolsar(referencia, monto)
        except PasarelaNoDisponible:
            registro.exception("La pasarela no respondió al reembolso de %s.", referencia)
            return False
        if not resultado.aprobado:
            registro.error("Reembolso de %s rechazado: %s", referencia, resultado.motivo)
        return resultado.aprobado

    def _avisar(self, notificacion: Notificacion) -> None:
        try:
            self._mensajeria.enviar(notificacion)
        except Exception:  # P-08: lo ya guardado se conserva y el aviso no se reintenta
            registro.exception("No se envió el aviso: %s", notificacion.asunto)

    def _comprador(self, documento: str) -> Comprador:
        comprador = self._compradores.obtener(documento)
        if comprador is None:
            raise ValueError(f"No existe el comprador {documento}.")
        return comprador

    def _bloquear_reserva(self, reserva_id: int) -> tuple[Reserva, Evento]:
        encontrada = self._reservas.obtener_bloqueada(reserva_id)
        if encontrada is None:
            raise ValueError(f"No existe la reserva {reserva_id}.")
        return encontrada

    def _bloquear_pago(self, pago_id: int) -> Pago:
        pago = self._pagos.obtener_bloqueado(pago_id)
        if pago is None:
            raise ValueError(f"No existe el pago {pago_id}.")
        return pago


def _esta_pendiente(pago: Pago) -> bool:
    return pago.estado is EstadoPago.PENDIENTE


def _espera_respuesta(pago: Pago) -> bool:
    """Excepción a la idempotencia para el aprobado que recibe CU-07 (ADR-005)."""
    return pago.estado is EstadoPago.INICIADO or (
        pago.estado is EstadoPago.RECHAZADO and pago.motivo == MOTIVO_SIN_RESPUESTA
    )


def _resumen(pago: Pago, referencia: str) -> ResultadoConfirmacion:
    return ResultadoConfirmacion(pago.reserva_id, pago.estado, referencia, pago.motivo)


def _aviso(comprador: Comprador, asunto: str, lineas: list[str]) -> Notificacion:
    return Notificacion(comprador.correo, comprador.celular, asunto, "\n".join(lineas))


def _aviso_de_rechazo(comprador: Comprador, evento: Evento, motivo: str | None) -> Notificacion:
    return _aviso(
        comprador,
        f"Tu pago fue rechazado: {evento.nombre}",
        [
            f"Evento: {evento.nombre}",
            f"Motivo: {motivo or 'la pasarela no informó el motivo'}",
            "Puedes pagar de nuevo antes de que venza tu reserva.",
        ],
    )


def _aviso_de_reembolso(contexto: _Contexto, referencia: str) -> Notificacion:
    """Evento, motivo, monto y referencia (P-04)."""
    return _aviso(
        contexto.comprador,
        f"Reembolso de tu pago: {contexto.evento.nombre}",
        [
            f"Evento: {contexto.evento.nombre}",
            f"Motivo: {contexto.pago.motivo}",
            f"Monto reembolsado: ${contexto.pago.monto} COP",
            f"Referencia del pago: {referencia}",
        ],
    )


def _aviso_de_reembolso_fallido(contexto: _Contexto, referencia: str) -> Notificacion:
    return _aviso(
        contexto.comprador,
        f"No pudimos reembolsar tu pago: {contexto.evento.nombre}",
        [
            f"Evento: {contexto.evento.nombre}",
            f"Motivo: {contexto.pago.motivo}",
            f"Monto: ${contexto.pago.monto} COP",
            f"Referencia del pago: {referencia}",
            "No se emitieron boletas. Comunícate directamente con la pasarela de pago.",
        ],
    )


def _id(identificador: int | None) -> int:
    """Las entidades leídas por los repositorios siempre tienen id."""
    if identificador is None:
        raise ValueError("Entidad sin identificador: no viene del repositorio.")
    return identificador
