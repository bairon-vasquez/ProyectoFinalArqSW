"""Servicio ServicioEditarEvento (CU-02; plan de CU-02, Reglas del servicio)."""

from nucleo.dominio.evento import Localidad
from nucleo.dominio.excepciones import EventoNoEncontrado
from nucleo.puertos.entrada.editar_evento import EditarEvento, SolicitudEditarEvento
from nucleo.puertos.entrada.registrar_evento import EventoRegistrado, LocalidadRegistrada
from nucleo.puertos.salida.reloj import Reloj
from nucleo.puertos.salida.repositorios import RepositorioEventos, UnidadDeTrabajo


class ServicioEditarEvento(EditarEvento):
    """Edita en una transacción que bloquea el evento, para no cruzarse con la publicación
    (ADR-006, CU02-E09)."""

    def __init__(
        self,
        unidad_de_trabajo: UnidadDeTrabajo,
        eventos: RepositorioEventos,
        reloj: Reloj,
    ) -> None:
        self._unidad_de_trabajo = unidad_de_trabajo
        self._eventos = eventos
        self._reloj = reloj

    def editar(self, solicitud: SolicitudEditarEvento) -> EventoRegistrado:
        with self._unidad_de_trabajo:
            evento = self._eventos.obtener_bloqueado(solicitud.evento_id)
            if evento is None:
                raise EventoNoEncontrado(f"No existe el evento {solicitud.evento_id}.")
            evento.editar(
                solicitud.nombre,
                solicitud.fecha,
                solicitud.hora_inicio,
                solicitud.lugar,
                tuple(Localidad(d.nombre, d.aforo, d.precio) for d in solicitud.localidades),
                self._reloj.ahora(),
            )
            guardado = self._eventos.reemplazar(evento)
            self._unidad_de_trabajo.confirmar()
        return EventoRegistrado(
            id=solicitud.evento_id,
            nombre=guardado.nombre,
            fecha=guardado.fecha,
            hora_inicio=guardado.hora_inicio,
            lugar=guardado.lugar,
            estado=guardado.estado,
            localidades=tuple(
                LocalidadRegistrada(loc.id, loc.nombre, loc.aforo, loc.precio)
                for loc in guardado.localidades
            ),
        )
