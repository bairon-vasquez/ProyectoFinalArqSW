"""Servicio ServicioPublicarEvento (CU-03; plan de CU-03, sección 3)."""

from nucleo.dominio.evento import Evento
from nucleo.dominio.excepciones import EventoNoEncontrado
from nucleo.puertos.entrada.publicar_evento import (
    EventoPublicado,
    PublicarEvento,
    SolicitudPublicarEvento,
)
from nucleo.puertos.entrada.registrar_evento import LocalidadRegistrada
from nucleo.puertos.salida.reloj import Reloj
from nucleo.puertos.salida.repositorios import RepositorioEventos, UnidadDeTrabajo


class ServicioPublicarEvento(PublicarEvento):
    """Publica un borrador en una transacción y lista los borradores."""

    def __init__(
        self,
        unidad_de_trabajo: UnidadDeTrabajo,
        eventos: RepositorioEventos,
        reloj: Reloj,
    ) -> None:
        self._unidad_de_trabajo = unidad_de_trabajo
        self._eventos = eventos
        self._reloj = reloj

    def publicar(self, solicitud: SolicitudPublicarEvento) -> EventoPublicado:
        ahora = self._reloj.ahora()
        with self._unidad_de_trabajo:
            # Bloquea la fila: dos publicaciones, o publicar y editar, van una tras otra.
            evento = self._eventos.obtener_bloqueado(solicitud.evento_id)
            if evento is None:
                raise EventoNoEncontrado(f"No existe el evento {solicitud.evento_id}.")
            evento.publicar(ahora)
            self._eventos.actualizar(evento)
            self._unidad_de_trabajo.confirmar()
        return _a_respuesta(evento)

    def listar_borradores(self) -> tuple[EventoPublicado, ...]:
        with self._unidad_de_trabajo:
            return tuple(_a_respuesta(evento) for evento in self._eventos.listar_borradores())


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
