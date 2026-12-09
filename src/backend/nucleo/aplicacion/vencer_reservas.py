"""Servicio ServicioVencerReservas (CU-09; plan de CU-09, Reglas del servicio)."""

import logging
from datetime import datetime

from nucleo.dominio.reserva import EstadoReserva
from nucleo.puertos.entrada.vencer_reservas import ResultadoVencimiento, VencerReservas
from nucleo.puertos.salida.reloj import Reloj
from nucleo.puertos.salida.repositorios import (
    RepositorioPagos,
    RepositorioReservas,
    UnidadDeTrabajo,
)

registro = logging.getLogger(__name__)


class ServicioVencerReservas(VencerReservas):
    """Una transacción por reserva, con los bloqueos en el orden reserva y pago (ADR-006)."""

    def __init__(
        self,
        unidad_de_trabajo: UnidadDeTrabajo,
        reservas: RepositorioReservas,
        pagos: RepositorioPagos,
        reloj: Reloj,
    ) -> None:
        self._unidad_de_trabajo = unidad_de_trabajo
        self._reservas = reservas
        self._pagos = pagos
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
        identificador del pago rechazado por falta de respuesta."""
        with self._unidad_de_trabajo:
            encontrada = self._reservas.obtener_bloqueada(reserva_id)
            if encontrada is None:
                return False, None
            reserva = encontrada[0]
            por_procesar = (EstadoReserva.VIGENTE, EstadoReserva.ANULADA)
            if reserva.estado not in por_procesar or not reserva.cumplio_su_plazo(ahora):
                return False, None
            vencida = reserva.estado is EstadoReserva.VIGENTE
            if vencida:
                reserva.vencer(ahora)
                self._reservas.actualizar(reserva)
            pago_id = self._rechazar_pago_sin_respuesta(reserva_id)
            self._unidad_de_trabajo.confirmar()
        return vencida, pago_id

    def _rechazar_pago_sin_respuesta(self, reserva_id: int) -> int | None:
        pago = self._pagos.obtener_iniciado_bloqueado(reserva_id)
        if pago is None:
            return None
        pago.rechazar_sin_respuesta()
        self._pagos.actualizar(pago)
        return pago.id
