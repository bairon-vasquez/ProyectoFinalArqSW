"""Evento y sus localidades (vista lógica; RN-01, RN-02, RN-11; plan de CU-01)."""

from collections.abc import Sequence
from dataclasses import dataclass
from datetime import date, datetime, time
from enum import Enum
from typing import Any

from nucleo.dominio.excepciones import (
    EventoInvalido,
    EventoNoEnBorrador,
    EventoNoPublicado,
)


class EstadoEvento(Enum):
    BORRADOR = "borrador"
    PUBLICADO = "publicado"
    CANCELADO = "cancelado"


@dataclass(frozen=True)
class Localidad:
    """Zona del escenario con aforo y precio propios, en COP enteros (RN-01, S-13).

    Es inmutable: para cambiarla se reemplaza por otra a través del Evento, que comprueba su
    estado (RN-02).
    """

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
    localidades: Sequence[Localidad] = ()
    estado: EstadoEvento = EstadoEvento.BORRADOR
    id: int | None = None

    def __setattr__(self, nombre: str, valor: Any) -> None:
        """Las localidades se guardan como tupla y, fuera de BORRADOR, no se reemplazan (RN-02,
        CU03-E04). La primera asignación es la del constructor, que admite cualquier estado."""
        if nombre == "localidades":
            if nombre in self.__dict__:
                self._exigir_borrador()
            valor = tuple(valor)
        super().__setattr__(nombre, valor)

    def agregar_localidad(self, localidad: Localidad) -> None:
        """Agrega una localidad, solo en BORRADOR (RN-02, CU03-E04)."""
        self._cambiar_localidades((*self.localidades, localidad))

    def cambiar_localidad(self, nombre: str, nueva: Localidad) -> None:
        """Reemplaza la localidad de ese nombre, solo en BORRADOR (RN-02, CU03-E04)."""
        self._cambiar_localidades(
            tuple(nueva if loc.nombre == nombre else loc for loc in self.localidades)
        )

    def quitar_localidad(self, nombre: str) -> None:
        """Quita la localidad de ese nombre, solo en BORRADOR (RN-02)."""
        self._cambiar_localidades(tuple(loc for loc in self.localidades if loc.nombre != nombre))

    def _cambiar_localidades(self, localidades: tuple[Localidad, ...]) -> None:
        self._exigir_borrador()
        _validar_localidades(localidades)
        self.localidades = localidades

    def _exigir_borrador(self) -> None:
        if self.estado is not EstadoEvento.BORRADOR:
            raise EventoNoEnBorrador(f"El evento no está en borrador: está {self.estado.value}.")

    def editar(
        self,
        nombre: str,
        fecha: date,
        hora_inicio: time,
        lugar: str,
        localidades: Sequence[Localidad],
        ahora: datetime,
    ) -> None:
        """Reemplaza los datos y las localidades de un borrador (CU-02, S-08).

        Lanza EventoNoEnBorrador (CU02-E04, E05) o EventoInvalido con el dato que falla, con las
        mismas reglas del registro (E03). Si falla, el evento no cambia.
        """
        self._exigir_borrador()
        valido = Evento.registrar(nombre, fecha, hora_inicio, lugar, localidades, ahora)
        self.nombre = valido.nombre
        self.fecha = valido.fecha
        self.hora_inicio = valido.hora_inicio
        self.lugar = valido.lugar
        self.localidades = valido.localidades

    def inicio(self, ahora: datetime) -> datetime:
        """Fecha y hora de inicio en la misma zona horaria que `ahora` (S-14)."""
        return datetime.combine(self.fecha, self.hora_inicio, tzinfo=ahora.tzinfo)

    def publicar(self, ahora: datetime) -> None:
        """Pasa de BORRADOR a PUBLICADO; desde entonces sus localidades no cambian (RN-02).

        `ahora` llega del puerto Reloj. Lanza EventoNoEnBorrador (CU03-E05, E06) o EventoInvalido
        si no tiene localidades o si su fecha y hora de inicio ya pasaron (CU03-E10, P-03).
        """
        self._exigir_borrador()
        if not self.localidades:
            raise EventoInvalido("El evento necesita al menos una localidad.")
        if self.inicio(ahora) <= ahora:
            raise EventoInvalido("La fecha y hora de inicio ya pasaron.")
        self.estado = EstadoEvento.PUBLICADO

    def cancelar(self) -> None:
        """Pasa de PUBLICADO a CANCELADO, también si ya inició (RN-10; D-02 de CU-04).

        Lanza EventoNoPublicado si está en borrador o ya cancelado (CU04-E06, E07).
        """
        if self.estado is not EstadoEvento.PUBLICADO:
            raise EventoNoPublicado(
                f"Solo se cancela un evento publicado: este está {self.estado.value}."
            )
        self.estado = EstadoEvento.CANCELADO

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
        localidades: Sequence[Localidad],
        ahora: datetime,
    ) -> "Evento":
        """Crea el evento en BORRADOR si cumple las invariantes del plan de CU-01.

        Lanza EventoInvalido con el dato que falla (CU01-E04 a E08 y E10).
        """
        _exigir_texto("nombre", nombre)
        _exigir_texto("lugar", lugar)
        evento = cls(nombre, fecha, hora_inicio, lugar, localidades, EstadoEvento.BORRADOR)
        if evento.inicio(ahora) <= ahora:
            raise EventoInvalido("La fecha y hora de inicio ya pasaron.")
        _validar_localidades(evento.localidades)
        return evento


def _exigir_texto(dato: str, valor: str) -> None:
    if not valor or not valor.strip():
        raise EventoInvalido(f"Falta el dato obligatorio: {dato}.")


def _es_entero_positivo(valor: int) -> bool:
    return isinstance(valor, int) and not isinstance(valor, bool) and valor > 0


def _validar_localidades(localidades: Sequence[Localidad]) -> None:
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
