"""Evento y sus localidades (vista lógica; RN-01, RN-02, RN-11; plan de CU-01)."""

from dataclasses import dataclass, field
from datetime import date, datetime, time
from enum import Enum

from nucleo.dominio.excepciones import EventoInvalido, EventoNoEnBorrador


class EstadoEvento(Enum):
    BORRADOR = "borrador"
    PUBLICADO = "publicado"
    CANCELADO = "cancelado"


@dataclass
class Localidad:
    """Zona del escenario con aforo y precio propios, en COP enteros (RN-01, S-13)."""

    nombre: str
    aforo: int
    precio: int
    id: int | None = None

    def cupo_disponible(self, pagadas: int, en_reservas_vigentes: int) -> int:
        """Aforo menos boletas pagadas y boletas en reservas vigentes; nunca negativo (RN-03)."""
        return max(0, self.aforo - pagadas - en_reservas_vigentes)


@dataclass
class Evento:
    """Concierto, obra o conferencia. La fecha y la hora de inicio van separadas (P-07 de CU-01).

    Se puede construir en cualquier estado (por ejemplo, al leerlo de la base); las invariantes
    del registro se comprueban en Evento.registrar.
    """

    nombre: str
    fecha: date
    hora_inicio: time
    lugar: str
    localidades: list[Localidad] = field(default_factory=list)
    estado: EstadoEvento = EstadoEvento.BORRADOR
    id: int | None = None

    def inicio(self, ahora: datetime) -> datetime:
        """Fecha y hora de inicio en la misma zona horaria que `ahora` (S-14)."""
        return datetime.combine(self.fecha, self.hora_inicio, tzinfo=ahora.tzinfo)

    def publicar(self, ahora: datetime) -> None:
        """Pasa de BORRADOR a PUBLICADO; desde entonces sus localidades no cambian (RN-02).

        `ahora` llega del puerto Reloj. Lanza EventoNoEnBorrador (CU03-E05, E06) o EventoInvalido
        si no tiene localidades o si su fecha y hora de inicio ya pasaron (CU03-E10, P-03).
        """
        if self.estado is not EstadoEvento.BORRADOR:
            raise EventoNoEnBorrador(f"El evento no está en borrador: está {self.estado.value}.")
        if not self.localidades:
            raise EventoInvalido("El evento necesita al menos una localidad.")
        if self.inicio(ahora) <= ahora:
            raise EventoInvalido("La fecha y hora de inicio ya pasaron.")
        self.estado = EstadoEvento.PUBLICADO

    def venta_abierta(self, ahora: datetime) -> bool:
        """Solo un evento PUBLICADO admite reservas y pagos, y hasta su hora de inicio (RN-02,
        RN-11). `ahora` llega del puerto Reloj."""
        return self.estado is EstadoEvento.PUBLICADO and ahora < self.inicio(ahora)

    @classmethod
    def registrar(
        cls,
        nombre: str,
        fecha: date,
        hora_inicio: time,
        lugar: str,
        localidades: list[Localidad],
        ahora: datetime,
    ) -> "Evento":
        """Crea el evento en BORRADOR si cumple las invariantes del plan de CU-01.

        Lanza EventoInvalido con el dato que falla (CU01-E04 a E08 y E10).
        """
        _exigir_texto("nombre", nombre)
        _exigir_texto("lugar", lugar)
        evento = cls(nombre, fecha, hora_inicio, lugar, list(localidades), EstadoEvento.BORRADOR)
        if evento.inicio(ahora) <= ahora:
            raise EventoInvalido("La fecha y hora de inicio ya pasaron.")
        _validar_localidades(evento.localidades)
        return evento


def _exigir_texto(dato: str, valor: str) -> None:
    if not valor or not valor.strip():
        raise EventoInvalido(f"Falta el dato obligatorio: {dato}.")


def _es_entero_positivo(valor: int) -> bool:
    return isinstance(valor, int) and not isinstance(valor, bool) and valor > 0


def _validar_localidades(localidades: list[Localidad]) -> None:
    if not localidades:
        raise EventoInvalido("El evento necesita al menos una localidad.")
    nombres: set[str] = set()
    for localidad in localidades:
        _exigir_texto("nombre de la localidad", localidad.nombre)
        if not _es_entero_positivo(localidad.aforo):
            raise EventoInvalido(
                f"Aforo inválido en la localidad {localidad.nombre}: "
                "debe ser un entero mayor que 0."
            )
        if not _es_entero_positivo(localidad.precio):
            raise EventoInvalido(
                f"Precio inválido en la localidad {localidad.nombre}: "
                "debe ser un entero en COP mayor que 0."
            )
        clave = localidad.nombre.strip().casefold()
        if clave in nombres:
            raise EventoInvalido(f"Localidad repetida: {localidad.nombre}.")
        nombres.add(clave)
