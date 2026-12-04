"""Carga los eventos de demostración, ya publicados (T-00-10, TEC-07).

Supone una base vacía: no comprueba duplicados, porque RepositorioEventos todavía no tiene
consultas, así que correrlo dos veces repite los eventos. Para repetir la carga hay que reiniciar
la base:

    docker compose down -v
    docker compose up -d
    alembic upgrade head

Uso desde la raíz del repositorio, con el .env completo (PowerShell):

    $env:PYTHONPATH = "src/backend"
    python -m scripts.cargar_datos

Alembic no lee el .env: DATABASE_URL debe estar además en el entorno al migrar.
"""

from dataclasses import dataclass, replace
from datetime import datetime, time, timedelta

import arranque
from nucleo.dominio.evento import EstadoEvento, Evento, Localidad
from nucleo.puertos.salida.repositorios import RepositorioEventos, UnidadDeTrabajo


@dataclass(frozen=True)
class EventoDemo:
    nombre: str
    dias_desde_hoy: int
    hora_inicio: time
    lugar: str
    localidades: tuple[tuple[str, int, int], ...]  # nombre, aforo, precio en COP


EVENTOS_DEMO = (
    EventoDemo(
        "Concierto de la orquesta universitaria",
        30,
        time(19, 0),
        "Auditorio principal",
        (("General", 100, 30_000), ("Preferencial", 40, 60_000)),
    ),
    EventoDemo(
        "Obra del grupo de teatro",
        45,
        time(18, 30),
        "Teatro del campus",
        (("Platea", 80, 25_000), ("Balcón", 30, 15_005)),  # 15.005: redondeo de CU06-E18
    ),
    EventoDemo(
        "Conferencia de arte y ciudad",
        60,
        time(10, 0),
        "Aula máxima",
        (("General", 120, 20_000), ("Primera fila", 20, 35_000)),
    ),
)


def crear_evento_publicado(demo: EventoDemo, ahora: datetime) -> Evento:
    """Valida los datos con Evento.registrar y lo deja PUBLICADO (las fechas son futuras)."""
    evento = Evento.registrar(
        nombre=demo.nombre,
        fecha=ahora.date() + timedelta(days=demo.dias_desde_hoy),
        hora_inicio=demo.hora_inicio,
        lugar=demo.lugar,
        localidades=[Localidad(*datos) for datos in demo.localidades],
        ahora=ahora,
    )
    return replace(evento, estado=EstadoEvento.PUBLICADO)


def cargar_eventos(
    unidad_de_trabajo: UnidadDeTrabajo, eventos: RepositorioEventos, ahora: datetime
) -> list[Evento]:
    """Guarda todos los eventos en una sola transacción: o entran todos o ninguno."""
    with unidad_de_trabajo:
        guardados = [eventos.agregar(crear_evento_publicado(demo, ahora)) for demo in EVENTOS_DEMO]
        unidad_de_trabajo.confirmar()
    return guardados


def main() -> None:
    configuracion = arranque.cargar_configuracion()
    reloj = arranque.crear_reloj(configuracion.reloj)
    unidad_de_trabajo, eventos = arranque.crear_persistencia_eventos(configuracion)
    for evento in cargar_eventos(unidad_de_trabajo, eventos, reloj.ahora()):
        localidades = ", ".join(
            f"{loc.nombre} ({loc.aforo}, ${loc.precio})" for loc in evento.localidades
        )
        print(
            f"[{evento.id}] {evento.nombre} | {evento.estado.name} | {evento.fecha} | {localidades}"
        )


if __name__ == "__main__":
    main()
