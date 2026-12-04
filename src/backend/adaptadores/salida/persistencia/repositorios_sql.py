"""Repositorios sobre PostgreSQL (ADR-006). Trabajan dentro de la unidad de trabajo abierta:
no confirman ni revierten; eso lo decide el caso de uso.
"""

from adaptadores.salida.persistencia.mapeadores import evento_a_dominio, evento_a_modelo
from adaptadores.salida.persistencia.unidad_trabajo import UnidadDeTrabajoSQLAlchemy
from nucleo.dominio.evento import Evento, Localidad
from nucleo.puertos.salida.repositorios import RepositorioEventos


class RepositorioEventosSQL(RepositorioEventos):
    """Eventos con sus localidades."""

    def __init__(self, unidad_de_trabajo: UnidadDeTrabajoSQLAlchemy) -> None:
        self._unidad_de_trabajo = unidad_de_trabajo

    def agregar(self, evento: Evento) -> Evento:
        modelo = evento_a_modelo(evento)
        sesion = self._unidad_de_trabajo.sesion
        sesion.add(modelo)
        sesion.flush()  # la base asigna los identificadores sin confirmar todavía
        return evento_a_dominio(modelo)

    def obtener_localidad_bloqueada(self, localidad_id: int) -> tuple[Evento, Localidad] | None:
        raise NotImplementedError("El bloqueo de la localidad lo implementa la tarea T-06-12")

    def obtener(self, evento_id: int) -> Evento | None:
        raise NotImplementedError("T-03-02")

    def actualizar(self, evento: Evento) -> None:
        raise NotImplementedError("T-03-02")

    def listar_borradores(self) -> list[Evento]:
        raise NotImplementedError("T-03-02")
