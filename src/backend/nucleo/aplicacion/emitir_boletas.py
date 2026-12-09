"""Caso de uso CU-08: emitir y enviar boletas con QR (plan de CU-08, RN-08, ADR-006)."""

import logging
from collections.abc import Callable

from nucleo.dominio.comprador import Comprador
from nucleo.dominio.evento import Evento
from nucleo.dominio.excepciones import CodigoRepetido, EmisionFallida
from nucleo.dominio.notificacion import Notificacion
from nucleo.dominio.reserva import Boleta, Reserva, generar_codigo
from nucleo.puertos.entrada.emitir_boletas import EmitirBoletas
from nucleo.puertos.salida.generador_qr import GeneradorQR
from nucleo.puertos.salida.repositorios import (
    RepositorioCompradores,
    RepositorioReservas,
    UnidadDeTrabajo,
)
from nucleo.puertos.salida.servicio_mensajeria import ServicioMensajeria

INTENTOS_POR_BOLETA = 3  # D-06

registro = logging.getLogger(__name__)


class ServicioEmitirBoletas(EmitirBoletas):
    """`emitir` usa la transacción que abrió PagarReserva; `enviar` abre la suya, corta, solo para
    leer, y genera los QR y envía con ella ya cerrada (ADR-006)."""

    def __init__(
        self,
        unidad_de_trabajo: UnidadDeTrabajo,
        reservas: RepositorioReservas,
        compradores: RepositorioCompradores,
        generador_qr: GeneradorQR,
        mensajeria: ServicioMensajeria,
        nuevo_codigo: Callable[[], str] = generar_codigo,
    ) -> None:
        self._unidad_de_trabajo = unidad_de_trabajo
        self._reservas = reservas
        self._compradores = compradores
        self._generador_qr = generador_qr
        self._mensajeria = mensajeria
        self._nuevo_codigo = nuevo_codigo

    def emitir(self, reserva: Reserva) -> None:
        if reserva.id is None:
            raise ValueError("Reserva sin identificador: no viene del repositorio.")
        for _ in range(reserva.cantidad):
            self._guardar_boleta(reserva.id)

    def enviar(self, reserva_id: int) -> None:
        try:
            notificacion = self._preparar_notificacion(reserva_id)
            self._mensajeria.enviar(notificacion)
        except Exception:  # D-08: el pago ya está confirmado; se registra y no se reintenta
            registro.exception("No se enviaron las boletas de la reserva %s.", reserva_id)

    def _guardar_boleta(self, reserva_id: int) -> None:
        for _ in range(INTENTOS_POR_BOLETA):
            try:
                self._reservas.agregar_boleta(Boleta(reserva_id, self._nuevo_codigo()))
                return
            except CodigoRepetido:
                registro.warning("Código de boleta repetido en la reserva %s.", reserva_id)
        raise EmisionFallida(
            "El pago no se pudo confirmar. No pagues de nuevo; si te cobraron, "
            "comunícate con la pasarela."
        )

    def _preparar_notificacion(self, reserva_id: int) -> Notificacion:
        reserva, evento, comprador, codigos = self._leer_datos(reserva_id)
        return Notificacion(
            correo=comprador.correo,
            celular=comprador.celular,
            asunto=f"Tus boletas: {evento.nombre}",
            cuerpo=_redactar_cuerpo(reserva, evento, codigos),
            adjuntos=tuple(self._generador_qr.generar(codigo) for codigo in codigos),
        )

    def _leer_datos(self, reserva_id: int) -> tuple[Reserva, Evento, Comprador, list[str]]:
        with self._unidad_de_trabajo:
            encontrada = self._reservas.obtener_bloqueada(reserva_id)
            if encontrada is None:
                raise ValueError(f"No existe la reserva {reserva_id}.")
            reserva, evento = encontrada
            comprador = self._compradores.obtener(reserva.documento)
            if comprador is None:
                raise ValueError(f"No existe el comprador de la reserva {reserva_id}.")
            codigos = [boleta.codigo for boleta in self._reservas.listar_boletas(reserva_id)]
        return reserva, evento, comprador, codigos


def _redactar_cuerpo(reserva: Reserva, evento: Evento, codigos: list[str]) -> str:
    """Datos de D-04, sin el monto. Los códigos van en el mismo orden que los QR (D-03)."""
    localidad = next(loc for loc in evento.localidades if loc.id == reserva.localidad_id)
    return "\n".join(
        [
            f"Evento: {evento.nombre}",
            f"Fecha: {evento.fecha:%d/%m/%Y}",
            f"Hora de inicio: {evento.hora_inicio:%H:%M}",
            f"Lugar: {evento.lugar}",
            f"Localidad: {localidad.nombre}",
            f"Cantidad: {reserva.cantidad}",
            "Códigos:",
            *codigos,
        ]
    )
