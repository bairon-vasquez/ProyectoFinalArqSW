"""Servicio ServicioPagarReserva (CU-07; plan de CU-07, Flujo; ADR-005 y ADR-006)."""

from datetime import datetime

from nucleo.dominio.evento import Evento
from nucleo.dominio.excepciones import (
    PagoPendiente,
    PasarelaNoDisponible,
    ReservaNoEncontrada,
    ReservaVencida,
    ReservaYaPagada,
    VentaCerrada,
)
from nucleo.dominio.pago import EstadoPago, Pago, SolicitudPago
from nucleo.dominio.reserva import EstadoReserva, Reserva
from nucleo.puertos.entrada.emitir_boletas import EmitirBoletas
from nucleo.puertos.entrada.pagar_reserva import (
    PagarReserva,
    ResultadoPagarReserva,
    SolicitudPagarReserva,
)
from nucleo.puertos.salida.pasarela_pago import PasarelaPago
from nucleo.puertos.salida.reloj import Reloj
from nucleo.puertos.salida.repositorios import (
    RepositorioPagos,
    RepositorioReservas,
    UnidadDeTrabajo,
)

MOTIVO_ERROR_PASARELA = "error técnico de la pasarela"


class ServicioPagarReserva(PagarReserva):
    """Dos transacciones cortas alrededor de la llamada a la pasarela, sin bloqueos mientras se
    espera su respuesta (ADR-006). Orden de bloqueos: reserva y luego pago."""

    def __init__(
        self,
        unidad_de_trabajo: UnidadDeTrabajo,
        reservas: RepositorioReservas,
        pagos: RepositorioPagos,
        pasarela: PasarelaPago,
        reloj: Reloj,
        boletas: EmitirBoletas,
    ) -> None:
        self._unidad_de_trabajo = unidad_de_trabajo
        self._reservas = reservas
        self._pagos = pagos
        self._pasarela = pasarela
        self._reloj = reloj
        self._boletas = boletas

    def pagar(self, solicitud: SolicitudPagarReserva) -> ResultadoPagarReserva:
        ahora = self._reloj.ahora()  # una sola vez: el plazo se evalúa al momento de la solicitud
        reserva, pago = self._registrar_intento(solicitud.reserva_id, ahora)
        cobro = SolicitudPago(self._id(reserva.id), reserva.documento, reserva.monto)
        try:
            resultado = self._pasarela.iniciar_pago(cobro)
        except PasarelaNoDisponible:
            self._guardar_resultado(pago, EstadoPago.RECHAZADO, None, MOTIVO_ERROR_PASARELA)
            raise
        self._guardar_resultado(pago, resultado.estado, resultado.referencia, resultado.motivo)
        if resultado.estado is EstadoPago.APROBADO:
            self._boletas.enviar(self._id(reserva.id))  # después de confirmar (ADR-006)
        return ResultadoPagarReserva(
            reserva_id=self._id(reserva.id),
            estado=resultado.estado,
            referencia=resultado.referencia,
            motivo=resultado.motivo,
        )

    def _registrar_intento(self, reserva_id: int, ahora: datetime) -> tuple[Reserva, Pago]:
        """Transacción 1: bloquea la reserva, valida y crea el pago INICIADO."""
        with self._unidad_de_trabajo:
            encontrada = self._reservas.obtener_bloqueada(reserva_id)
            if encontrada is None:
                raise ReservaNoEncontrada(f"No existe la reserva {reserva_id}.")
            reserva, evento = encontrada
            self._validar(reserva, evento, ahora)
            pago = self._pagos.agregar(Pago(reserva_id=reserva_id, monto=reserva.monto))
            self._unidad_de_trabajo.confirmar()
        return reserva, pago

    def _validar(self, reserva: Reserva, evento: Evento, ahora: datetime) -> None:
        if reserva.estado is EstadoReserva.CONFIRMADA:
            raise ReservaYaPagada("La reserva ya está pagada.")
        if not reserva.esta_vigente(ahora):
            raise ReservaVencida("La reserva venció: pasaron sus 10 minutos.")
        if not evento.venta_abierta(ahora):
            raise VentaCerrada("La venta del evento está cerrada.")
        if self._pagos.tiene_pago_activo(self._id(reserva.id)):
            raise PagoPendiente("La reserva tiene un pago en curso: espera su respuesta.")

    def _guardar_resultado(
        self,
        pago: Pago,
        estado: EstadoPago,
        referencia: str | None,
        motivo: str | None,
    ) -> None:
        """Transacción 2: guarda el resultado; si es APROBADO, confirma la reserva y emite sus
        boletas en la misma transacción. Bloquea la reserva antes que el pago
        (orden del ADR-006)."""
        with self._unidad_de_trabajo:
            reserva = (
                self._bloquear_reserva(pago.reserva_id) if estado is EstadoPago.APROBADO else None
            )
            bloqueado = self._pagos.obtener_bloqueado(self._id(pago.id))
            if bloqueado is None:
                raise ValueError(f"El pago {pago.id} registrado en la transacción 1 no existe.")
            bloqueado.estado, bloqueado.referencia, bloqueado.motivo = estado, referencia, motivo
            self._pagos.actualizar(bloqueado)
            if reserva is not None:
                reserva.confirmar()
                self._reservas.actualizar(reserva)
                self._boletas.emitir(reserva)
            self._unidad_de_trabajo.confirmar()

    def _bloquear_reserva(self, reserva_id: int) -> Reserva:
        encontrada = self._reservas.obtener_bloqueada(reserva_id)
        if encontrada is None:
            raise ReservaNoEncontrada(f"No existe la reserva {reserva_id}.")
        return encontrada[0]

    @staticmethod
    def _id(identificador: int | None) -> int:
        """Las entidades leídas o guardadas por los repositorios siempre tienen id."""
        if identificador is None:
            raise ValueError("Entidad sin identificador: no viene del repositorio.")
        return identificador
