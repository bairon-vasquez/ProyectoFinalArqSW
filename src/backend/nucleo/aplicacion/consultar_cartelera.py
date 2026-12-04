"""Servicio ServicioConsultarCartelera (CU-05; plan de CU-05, Flujo)."""

from nucleo.dominio.evento import Evento
from nucleo.puertos.entrada.consultar_cartelera import (
    ConsultarCartelera,
    EventoEnCartelera,
    LocalidadEnCartelera,
)
from nucleo.puertos.salida.reloj import Reloj
from nucleo.puertos.salida.repositorios import (
    BoletasOcupadas,
    RepositorioEventos,
    RepositorioReservas,
    UnidadDeTrabajo,
)


class ServicioConsultarCartelera(ConsultarCartelera):
    """Consulta de solo lectura: no bloquea ni confirma. La unidad de trabajo solo da la sesión
    en la que leen los repositorios."""

    def __init__(
        self,
        unidad_de_trabajo: UnidadDeTrabajo,
        eventos: RepositorioEventos,
        reservas: RepositorioReservas,
        reloj: Reloj,
    ) -> None:
        self._unidad_de_trabajo = unidad_de_trabajo
        self._eventos = eventos
        self._reservas = reservas
        self._reloj = reloj

    def consultar(self) -> tuple[EventoEnCartelera, ...]:
        ahora = self._reloj.ahora()  # una sola vez por consulta (ADR-007)
        with self._unidad_de_trabajo:
            abiertos = [e for e in self._eventos.listar_publicados() if e.venta_abierta(ahora)]
            ids = [_id(loc.id) for evento in abiertos for loc in evento.localidades]
            ocupadas = self._reservas.contar_boletas_ocupadas(ids, ahora) if ids else {}
        abiertos.sort(key=lambda evento: (evento.fecha, evento.hora_inicio))  # spec P-02
        return tuple(_en_cartelera(evento, ocupadas) for evento in abiertos)


def _en_cartelera(evento: Evento, ocupadas: dict[int, BoletasOcupadas]) -> EventoEnCartelera:
    localidades = []
    for localidad in evento.localidades:
        ocupado = ocupadas.get(_id(localidad.id), BoletasOcupadas(0, 0))
        cupo = localidad.cupo_disponible(ocupado.pagadas, ocupado.en_reservas_vigentes)
        localidades.append(
            LocalidadEnCartelera(_id(localidad.id), localidad.nombre, localidad.precio, cupo)
        )
    return EventoEnCartelera(
        id=_id(evento.id),
        nombre=evento.nombre,
        fecha=evento.fecha,
        hora_inicio=evento.hora_inicio,
        lugar=evento.lugar,
        localidades=tuple(localidades),
    )


def _id(identificador: int | None) -> int:
    """Las entidades leídas por los repositorios siempre tienen id."""
    if identificador is None:
        raise ValueError("Entidad sin identificador: no viene del repositorio.")
    return identificador
