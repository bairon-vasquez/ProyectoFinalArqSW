"""Servicio ServicioConsultarEstadoReserva (CU-11; plan de CU-11, Reglas del servicio)."""

from datetime import datetime

from nucleo.dominio.excepciones import ReservaNoEncontrada
from nucleo.dominio.pago import Pago
from nucleo.dominio.reserva import EstadoReserva, Reserva
from nucleo.puertos.entrada.consultar_estado_reserva import (
    ConsultarEstadoReserva,
    EstadoDeReserva,
    SolicitudEstadoReserva,
    UltimoPago,
)
from nucleo.puertos.salida.reloj import Reloj
from nucleo.puertos.salida.repositorios import (
    RepositorioEventos,
    RepositorioPagos,
    RepositorioReservas,
    UnidadDeTrabajo,
)


class ServicioConsultarEstadoReserva(ConsultarEstadoReserva):
    """Solo lee: no bloquea filas, no confirma la transacción y no llama a sistemas externos."""

    def __init__(
        self,
        unidad_de_trabajo: UnidadDeTrabajo,
        eventos: RepositorioEventos,
        reservas: RepositorioReservas,
        pagos: RepositorioPagos,
        reloj: Reloj,
    ) -> None:
        self._unidad_de_trabajo = unidad_de_trabajo
        self._eventos = eventos
        self._reservas = reservas
        self._pagos = pagos
        self._reloj = reloj

    def consultar(self, solicitud: SolicitudEstadoReserva) -> EstadoDeReserva:
        ahora = self._reloj.ahora()
        with self._unidad_de_trabajo:
            reserva = self._reservas.obtener(solicitud.reserva_id)
            # El mismo error en los dos casos, para no revelar que la reserva existe (D-02).
            if reserva is None or reserva.documento != solicitud.documento:
                raise ReservaNoEncontrada(f"No existe la reserva {solicitud.reserva_id}.")
            encontrada = self._eventos.obtener_por_localidad(reserva.localidad_id)
            if encontrada is None:
                raise ValueError(f"No existe la localidad {reserva.localidad_id}.")
            evento, localidad = encontrada
            pago = self._pagos.obtener_ultimo(solicitud.reserva_id)
            return EstadoDeReserva(
                reserva_id=solicitud.reserva_id,
                evento=evento.nombre,
                fecha=evento.fecha,
                hora_inicio=evento.hora_inicio,
                localidad=localidad.nombre,
                cantidad=reserva.cantidad,
                monto=reserva.monto,
                estado=_estado_ahora(reserva, ahora),
                vence_en=reserva.vence_en,
                pago=None if pago is None else _a_ultimo_pago(pago),
            )


def _estado_ahora(reserva: Reserva, ahora: datetime) -> EstadoReserva:
    """Una reserva que cumplió su plazo está vencida aunque la tarea periódica no la haya
    marcado (RN-05, CU11-E06). No cambia la entidad."""
    if reserva.estado is EstadoReserva.VIGENTE and reserva.cumplio_su_plazo(ahora):
        return EstadoReserva.VENCIDA
    return reserva.estado


def _a_ultimo_pago(pago: Pago) -> UltimoPago:
    return UltimoPago(pago.estado, pago.referencia, pago.motivo)
