"""Carga los datos de demostración: eventos ya publicados (T-00-10) y compradores de prueba para
los resultados del pago (T-07-22) y los tipos de público del SIA (T-06-20). Parte de TEC-07.

Se puede ejecutar varias veces: un evento que ya está en borrador o publicado (mismo nombre y
lugar) no se vuelve a crear, y los compradores se identifican por documento. Deja además un
evento en borrador para publicarlo desde la administración (CU-03).

Uso desde la raíz del repositorio, con el .env completo (PowerShell):

    $env:PYTHONPATH = "src/backend"
    python -m scripts.cargar_datos

Alembic no lee el .env: DATABASE_URL debe estar además en el entorno al migrar.
"""

from dataclasses import dataclass
from datetime import datetime, time, timedelta

import arranque
from nucleo.dominio.comprador import Comprador
from nucleo.dominio.evento import Evento, Localidad
from nucleo.puertos.salida.repositorios import (
    RepositorioCompradores,
    RepositorioEventos,
    UnidadDeTrabajo,
)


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


BORRADOR_DEMO = EventoDemo(
    "Recital de poesía",
    75,
    time(17, 0),
    "Sala de lectura",
    (("General", 60, 10_000),),
)


# Los documentos son los de respuestas_a.json y respuestas_b.json: de ellos depende el resultado
# del pago con cualquiera de las dos pasarelas.
COMPRADORES_PAGO = (
    Comprador("1000000001", "pago.aprobado@example.com", "3000000001"),  # aprobado
    Comprador("1000000002", "pago.rechazado@example.com", "3000000002"),  # rechazado
    Comprador("1000000003", "pago.pendiente@example.com", "3000000003"),  # pendiente
)

# Los documentos son los de sia.json: de ellos depende el tipo de público que responde el SIA
# simulado al reservar (T-06-20).
COMPRADORES_SIA = (
    Comprador("2000000001", "estudiante@example.com", "3000000011"),  # estudiante
    Comprador("2000000002", "egresado@example.com", "3000000012"),  # egresado
    Comprador("2000000003", "estudiante.egresado@example.com", "3000000013"),  # ambos
    Comprador("2000000004", "publico.general@example.com", "3000000014"),  # público general
    Comprador("2000000005", "sin.respuesta@example.com", "3000000015"),  # el SIA no responde
)

COMPRADORES_DEMO = COMPRADORES_PAGO + COMPRADORES_SIA


def crear_borrador(demo: EventoDemo, ahora: datetime) -> Evento:
    """Valida los datos con Evento.registrar, que deja el evento en BORRADOR."""
    return Evento.registrar(
        nombre=demo.nombre,
        fecha=ahora.date() + timedelta(days=demo.dias_desde_hoy),
        hora_inicio=demo.hora_inicio,
        lugar=demo.lugar,
        localidades=[Localidad(*datos) for datos in demo.localidades],
        ahora=ahora,
    )


def crear_evento_publicado(demo: EventoDemo, ahora: datetime) -> Evento:
    """Publica el borrador con la regla del dominio (las fechas son futuras)."""
    evento = crear_borrador(demo, ahora)
    evento.publicar(ahora)
    return evento


def cargar_eventos(eventos: RepositorioEventos, ahora: datetime) -> list[Evento]:
    """Agrega los eventos de demostración que falten y devuelve solo los nuevos."""
    existentes = {
        (evento.nombre, evento.lugar)
        for evento in (*eventos.listar_publicados(), *eventos.listar_borradores())
    }
    nuevos = [crear_evento_publicado(demo, ahora) for demo in EVENTOS_DEMO]
    nuevos.append(crear_borrador(BORRADOR_DEMO, ahora))
    return [eventos.agregar(e) for e in nuevos if (e.nombre, e.lugar) not in existentes]


def cargar_compradores(compradores: RepositorioCompradores) -> list[Comprador]:
    return [
        compradores.obtener_o_crear_bloqueado(demo.documento, demo.correo, demo.celular)
        for demo in COMPRADORES_DEMO
    ]


def cargar_datos(
    unidad_de_trabajo: UnidadDeTrabajo,
    eventos: RepositorioEventos,
    compradores: RepositorioCompradores,
    ahora: datetime,
) -> tuple[list[Evento], list[Comprador]]:
    """Guarda todo en una sola transacción: o entran todos los datos o ninguno."""
    with unidad_de_trabajo:
        cargados = cargar_eventos(eventos, ahora), cargar_compradores(compradores)
        unidad_de_trabajo.confirmar()
    return cargados


def main() -> None:
    configuracion = arranque.cargar_configuracion()
    reloj = arranque.crear_reloj(configuracion.reloj)
    persistencia = arranque.crear_persistencia_datos_demo(configuracion)
    eventos, compradores = cargar_datos(*persistencia, reloj.ahora())
    for evento in eventos:
        localidades = ", ".join(
            f"{loc.nombre} ({loc.aforo}, ${loc.precio})" for loc in evento.localidades
        )
        print(
            f"[{evento.id}] {evento.nombre} | {evento.estado.name} | {evento.fecha} | {localidades}"
        )
    for comprador in compradores:
        print(f"Comprador {comprador.documento} | {comprador.correo} | {comprador.celular}")


if __name__ == "__main__":
    main()
