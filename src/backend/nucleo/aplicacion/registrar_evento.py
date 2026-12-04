"""Servicio ServicioRegistrarEvento (CU-01; plan de CU-01, sección 3)."""

from nucleo.dominio.evento import Evento, Localidad
from nucleo.puertos.entrada.registrar_evento import (
    EventoRegistrado,
    LocalidadRegistrada,
    RegistrarEvento,
    SolicitudRegistrarEvento,
)
from nucleo.puertos.salida.reloj import Reloj
from nucleo.puertos.salida.repositorios import RepositorioEventos, UnidadDeTrabajo


class ServicioRegistrarEvento(RegistrarEvento):
    """Crea el evento en BORRADOR y lo guarda con sus localidades en una sola transacción."""

    def __init__(
        self,
        unidad_de_trabajo: UnidadDeTrabajo,
        eventos: RepositorioEventos,
        reloj: Reloj,
    ) -> None:
        self._unidad_de_trabajo = unidad_de_trabajo
        self._eventos = eventos
        self._reloj = reloj

    def registrar(self, solicitud: SolicitudRegistrarEvento) -> EventoRegistrado:
        evento = Evento.registrar(
            nombre=solicitud.nombre,
            fecha=solicitud.fecha,
            hora_inicio=solicitud.hora_inicio,
            lugar=solicitud.lugar,
            localidades=[Localidad(d.nombre, d.aforo, d.precio) for d in solicitud.localidades],
            ahora=self._reloj.ahora(),
        )
        with self._unidad_de_trabajo:
            guardado = self._eventos.agregar(evento)
            self._unidad_de_trabajo.confirmar()
        return _a_respuesta(guardado)


def _a_respuesta(evento: Evento) -> EventoRegistrado:
    return EventoRegistrado(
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
