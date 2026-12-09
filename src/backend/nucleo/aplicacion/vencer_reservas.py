"""Servicio ServicioVencerReservas (CU-09; plan de CU-09, Reglas del servicio)."""

import logging
from datetime import datetime

from nucleo.dominio.evento import Evento
from nucleo.dominio.notificacion import Notificacion
from nucleo.dominio.reserva import EstadoReserva
from nucleo.puertos.entrada.vencer_reservas import ResultadoVencimiento, VencerReservas
from nucleo.puertos.salida.reloj import Reloj
from nucleo.puertos.salida.repositorios import (
    RepositorioCompradores,
    RepositorioPagos,
    RepositorioReservas,
    UnidadDeTrabajo,
)
from nucleo.puertos.salida.servicio_mensajeria import ServicioMensajeria

registro = logging.getLogger(__name__)


class ServicioVencerReservas(VencerReservas):
    """Una transacción por reserva, con los bloqueos en el orden reserva y pago (ADR-006). El
    aviso al comprador se envía después de confirmarla."""

    def __init__(
        self,
        unidad_de_trabajo: UnidadDeTrabajo,
        reservas: RepositorioReservas,
        pagos: RepositorioPagos,
        compradores: RepositorioCompradores,
        mensajeria: ServicioMensajeria,
        reloj: Reloj,
    ) -> None:
        self._unidad_de_trabajo = unidad_de_trabajo
        self._reservas = reservas
        self._pagos = pagos
        self._compradores = compradores
        self._mensajeria = mensajeria
        self._reloj = reloj

    def vencer(self) -> ResultadoVencimiento:
        ahora = self._reloj.ahora()  # una sola vez por ciclo (ADR-007)
        with self._unidad_de_trabajo:
            candidatas = self._reservas.listar_por_vencer(ahora)
        vencidas: list[int] = []
        sin_respuesta: list[int] = []
        for reserva_id in candidatas:
            try:
                vencida, pago_id = self._vencer_una(reserva_id, ahora)
            except Exception:  # el fallo de una reserva no detiene a las demás
                registro.exception("No se pudo vencer la reserva %s", reserva_id)
                continue
            if vencida:
                vencidas.append(reserva_id)
            if pago_id is not None:
                sin_respuesta.append(pago_id)
        return ResultadoVencimiento(tuple(vencidas), tuple(sin_respuesta))

    def _vencer_una(self, reserva_id: int, ahora: datetime) -> tuple[bool, int | None]:
        """Con la reserva bloqueada vuelve a comprobar su estado. Devuelve si quedó vencida y el
        identificador del pago rechazado por falta de respuesta. Solo en ese caso avisa al
        comprador (P-01)."""
        aviso = None
        with self._unidad_de_trabajo:
            encontrada = self._reservas.obtener_bloqueada(reserva_id)
            if encontrada is None:
                return False, None
            reserva, evento = encontrada
            por_procesar = (EstadoReserva.VIGENTE, EstadoReserva.ANULADA)
            if reserva.estado not in por_procesar or not reserva.cumplio_su_plazo(ahora):
                return False, None
            vencida = reserva.estado is EstadoReserva.VIGENTE
            if vencida:
                reserva.vencer(ahora)
                self._reservas.actualizar(reserva)
            pago_id = self._rechazar_pago_sin_respuesta(reserva_id)
            if pago_id is not None:
                aviso = self._preparar_aviso(reserva.documento, evento)
            self._unidad_de_trabajo.confirmar()
        if aviso is not None:
            self._avisar(aviso, reserva_id)
        return vencida, pago_id

    def _rechazar_pago_sin_respuesta(self, reserva_id: int) -> int | None:
        pago = self._pagos.obtener_iniciado_bloqueado(reserva_id)
        if pago is None:
            return None
        pago.rechazar_sin_respuesta()
        self._pagos.actualizar(pago)
        return pago.id

    def _preparar_aviso(self, documento: str, evento: Evento) -> Notificacion:
        """Reserva vencida, sin boletas y, si hubo cobro, contactar a la pasarela (P-02)."""
        comprador = self._compradores.obtener(documento)
        if comprador is None:
            raise ValueError(f"No existe el comprador {documento}.")
        return Notificacion(
            correo=comprador.correo,
            celular=comprador.celular,
            asunto=f"Tu reserva venció: {evento.nombre}",
            cuerpo="\n".join(
                [
                    f"Tu reserva para {evento.nombre} venció y no se emitieron boletas.",
                    "Si te hicieron el cobro, comunícate directamente con la pasarela de pago.",
                ]
            ),
        )

    def _avisar(self, aviso: Notificacion, reserva_id: int) -> None:
        try:
            self._mensajeria.enviar(aviso)
        except Exception:  # P-04: el vencimiento ya está guardado y el aviso no se reintenta
            registro.exception("No se envió el aviso de la reserva %s.", reserva_id)
