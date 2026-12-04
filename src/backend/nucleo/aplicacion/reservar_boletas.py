"""Servicio ServicioReservarBoletas (CU-06; plan de CU-06, Flujo; ADR-005, ADR-006, ADR-007)."""

from datetime import datetime

from nucleo.dominio.comprador import TipoPublico
from nucleo.dominio.evento import EstadoEvento, Evento, Localidad
from nucleo.dominio.excepciones import (
    CantidadInvalida,
    CupoAgotado,
    DocumentoNoEncontrado,
    EventoNoDisponible,
    LimiteBoletasExcedido,
    LocalidadNoEncontrada,
    SIANoDisponible,
    VentaCerrada,
)
from nucleo.dominio.reserva import MAXIMO_BOLETAS, MINIMO_BOLETAS, Reserva
from nucleo.puertos.entrada.reservar_boletas import (
    ReservaCreada,
    ReservarBoletas,
    SolicitudReserva,
)
from nucleo.puertos.salida.consulta_sia import ConsultaSIA
from nucleo.puertos.salida.reloj import Reloj
from nucleo.puertos.salida.repositorios import (
    BoletasOcupadas,
    RepositorioCompradores,
    RepositorioEventos,
    RepositorioReservas,
    UnidadDeTrabajo,
)


class ServicioReservarBoletas(ReservarBoletas):
    """El SIA se consulta fuera de la transacción; dentro, se bloquea el comprador y luego la
    localidad (orden del ADR-006) y solo después se cuentan boletas y cupo."""

    def __init__(
        self,
        unidad_de_trabajo: UnidadDeTrabajo,
        eventos: RepositorioEventos,
        compradores: RepositorioCompradores,
        reservas: RepositorioReservas,
        sia: ConsultaSIA,
        reloj: Reloj,
    ) -> None:
        self._unidad_de_trabajo = unidad_de_trabajo
        self._eventos = eventos
        self._compradores = compradores
        self._reservas = reservas
        self._sia = sia
        self._reloj = reloj

    def reservar(self, solicitud: SolicitudReserva) -> ReservaCreada:
        ahora = self._reloj.ahora()  # una sola vez por operación (ADR-007)
        _validar_cantidad(solicitud.cantidad)
        tipo_publico, aviso_tarifa_general = self._consultar_sia(solicitud.documento)
        with self._unidad_de_trabajo:
            self._compradores.obtener_o_crear_bloqueado(
                solicitud.documento, solicitud.correo, solicitud.celular
            )
            evento, localidad = self._bloquear_localidad(solicitud.localidad_id, ahora)
            evento_id = _id(evento.id)
            localidad_id = _id(localidad.id)
            self._validar_maximo(solicitud, evento_id, ahora)
            self._validar_cupo(localidad, solicitud.cantidad, ahora)
            ya_tiene_descuento = self._reservas.tiene_descuento_en_evento(
                solicitud.documento, evento_id, ahora
            )
            reserva = self._reservas.agregar(
                Reserva.crear(
                    localidad_id=localidad_id,
                    documento=solicitud.documento,
                    cantidad=solicitud.cantidad,
                    precio=localidad.precio,
                    tipo_publico=tipo_publico,
                    ya_tiene_descuento=ya_tiene_descuento,
                    ahora=ahora,
                )
            )
            self._unidad_de_trabajo.confirmar()
        return ReservaCreada(
            reserva_id=reserva.id,
            localidad_id=localidad_id,
            cantidad=reserva.cantidad,
            precio_unitario=localidad.precio,
            con_descuento=reserva.con_descuento,
            monto=reserva.monto,
            vence_en=reserva.vence_en,
            aviso_tarifa_general=aviso_tarifa_general,
        )

    def _consultar_sia(self, documento: str) -> tuple[TipoPublico, bool]:
        """Sin respuesta o sin el documento: tarifa general con aviso (S-05). No es un error."""
        try:
            return self._sia.consultar_tipo_publico(documento), False
        except (SIANoDisponible, DocumentoNoEncontrado):
            return TipoPublico.NINGUNO, True

    def _bloquear_localidad(self, localidad_id: int, ahora: datetime) -> tuple[Evento, Localidad]:
        encontrada = self._eventos.obtener_localidad_bloqueada(localidad_id)
        if encontrada is None:
            raise LocalidadNoEncontrada(f"No existe la localidad {localidad_id}.")
        evento, localidad = encontrada
        if evento.estado is not EstadoEvento.PUBLICADO:
            raise EventoNoDisponible("El evento no está disponible para reservas.")
        if not evento.venta_abierta(ahora):
            raise VentaCerrada("La venta del evento está cerrada.")
        return evento, localidad

    def _validar_maximo(self, solicitud: SolicitudReserva, evento_id: int, ahora: datetime) -> None:
        """Máximo de 4 boletas por evento, sumando reservas vigentes y pagadas (RN-04)."""
        ya_tiene = self._reservas.contar_boletas_del_comprador(
            solicitud.documento, evento_id, ahora
        )
        if ya_tiene + solicitud.cantidad > MAXIMO_BOLETAS:
            raise LimiteBoletasExcedido(
                f"Máximo {MAXIMO_BOLETAS} boletas por evento: ya tienes {ya_tiene} y pides "
                f"{solicitud.cantidad}."
            )

    def _validar_cupo(self, localidad: Localidad, cantidad: int, ahora: datetime) -> None:
        """Se cuenta con la localidad ya bloqueada (RN-03, ADR-006)."""
        localidad_id = _id(localidad.id)
        ocupadas = self._reservas.contar_boletas_ocupadas([localidad_id], ahora).get(
            localidad_id, BoletasOcupadas(0, 0)
        )
        cupo = localidad.cupo_disponible(ocupadas.pagadas, ocupadas.en_reservas_vigentes)
        if cantidad > cupo:
            raise CupoAgotado(f"Cupo agotado: quedan {cupo} boletas en {localidad.nombre}.")


def _validar_cantidad(cantidad: int) -> None:
    """Antes de contar el máximo, para que 5 boletas den CantidadInvalida (CU06-E08)."""
    if not MINIMO_BOLETAS <= cantidad <= MAXIMO_BOLETAS:
        raise CantidadInvalida(
            f"Una reserva tiene de {MINIMO_BOLETAS} a {MAXIMO_BOLETAS} boletas; "
            f"se pidieron {cantidad}."
        )


def _id(identificador: int | None) -> int:
    """Las entidades leídas por los repositorios siempre tienen id."""
    if identificador is None:
        raise ValueError("Entidad sin identificador: no viene del repositorio.")
    return identificador
