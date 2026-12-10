"""Puertos de salida de persistencia (ADR-006).

Los repositorios (RepositorioEventos, RepositorioCompradores, RepositorioReservas y
RepositorioPagos) crecen con los métodos que agrega cada caso de uso. Sus implementaciones trabajan
dentro de la UnidadDeTrabajo abierta.
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass
from datetime import datetime
from types import TracebackType
from typing import Self

from nucleo.dominio.comprador import Comprador
from nucleo.dominio.evento import Evento, Localidad
from nucleo.dominio.pago import Pago
from nucleo.dominio.reserva import Boleta, Reserva


@dataclass(frozen=True)
class BoletasOcupadas:
    """Lo que ocupa el cupo de una localidad (RN-03). Las pagadas son la cantidad de las reservas
    CONFIRMADA, no filas de Boleta (vista lógica)."""

    pagadas: int
    en_reservas_vigentes: int


class RepositorioEventos(ABC):
    """Eventos con sus localidades."""

    @abstractmethod
    def agregar(self, evento: Evento) -> Evento:
        """Guarda un evento nuevo con sus localidades y lo devuelve con sus identificadores."""

    @abstractmethod
    def obtener_localidad_bloqueada(self, localidad_id: int) -> tuple[Evento, Localidad] | None:
        """Devuelve la localidad con su evento y bloquea la fila de la localidad (ADR-006).

        None si la localidad no existe.
        """

    @abstractmethod
    def obtener_por_localidad(self, localidad_id: int) -> tuple[Evento, Localidad] | None:
        """La localidad con su evento, sin bloquear ninguna fila (CU-11). None si no existe."""

    @abstractmethod
    def obtener_bloqueado(self, evento_id: int) -> Evento | None:
        """Devuelve el evento y bloquea su fila y las de sus localidades, en ese orden (CU-04,
        ADR-006). None si no existe.

        Quien reserva bloquea la localidad: termina antes, o espera y ve el evento ya cancelado.
        """

    @abstractmethod
    def obtener(self, evento_id: int) -> Evento | None:
        """Devuelve el evento con sus localidades. None si no existe (CU-03)."""

    @abstractmethod
    def actualizar(self, evento: Evento) -> None:
        """Guarda el nuevo estado del evento, por ejemplo PUBLICADO (CU-03)."""

    @abstractmethod
    def reemplazar(self, evento: Evento) -> Evento:
        """Guarda los datos del evento y reemplaza sus localidades; lo devuelve con los
        identificadores nuevos (CU-02)."""

    @abstractmethod
    def listar_borradores(self) -> list[Evento]:
        """Eventos en estado BORRADOR, con sus localidades (CU-03, P-01)."""

    @abstractmethod
    def listar_publicados(self) -> list[Evento]:
        """Eventos en estado PUBLICADO, con sus localidades, sin bloqueos (CU-05).

        Incluye los que ya iniciaron: el servicio los descarta con venta_abierta(ahora).
        """


class RepositorioCompradores(ABC):
    """Compradores, identificados por documento (S-10)."""

    @abstractmethod
    def obtener_o_crear_bloqueado(self, documento: str, correo: str, celular: str) -> Comprador:
        """Crea el comprador o actualiza su correo y celular (P-01 de CU-06) y bloquea su fila."""

    @abstractmethod
    def obtener(self, documento: str) -> Comprador | None:
        """Lee el comprador sin bloquear su fila. None si no existe (CU-08)."""


class RepositorioReservas(ABC):
    """Reservas de boletas. Toda vigencia se decide con la hora `ahora` recibida (ADR-007)."""

    @abstractmethod
    def contar_boletas_ocupadas(
        self, localidad_ids: list[int], ahora: datetime
    ) -> dict[int, BoletasOcupadas]:
        """Por localidad: boletas pagadas y en reservas vigentes. Lo usan CU-05 y CU-06."""

    @abstractmethod
    def contar_boletas_del_comprador(self, documento: str, evento_id: int, ahora: datetime) -> int:
        """Boletas del comprador en el evento, en reservas vigentes y pagadas (RN-04)."""

    @abstractmethod
    def tiene_descuento_en_evento(self, documento: str, evento_id: int, ahora: datetime) -> bool:
        """Si el comprador ya tiene una reserva vigente o pagada con descuento en el evento."""

    @abstractmethod
    def agregar(self, reserva: Reserva) -> Reserva:
        """Guarda la reserva y la devuelve con su identificador."""

    @abstractmethod
    def obtener(self, reserva_id: int) -> Reserva | None:
        """Lee la reserva sin bloquearla, para saber qué filas bloquear después (CU-10).

        None si no existe.
        """

    @abstractmethod
    def obtener_bloqueada(self, reserva_id: int) -> tuple[Reserva, Evento] | None:
        """Devuelve la reserva con su evento y bloquea la fila de la reserva (CU-07, ADR-006).

        None si la reserva no existe.
        """

    @abstractmethod
    def actualizar(self, reserva: Reserva) -> None:
        """Guarda el nuevo estado de la reserva (por ejemplo, CONFIRMADA)."""

    @abstractmethod
    def listar_por_vencer(self, ahora: datetime) -> list[int]:
        """Identificadores, sin bloqueo, de las reservas que cumplieron su plazo y están VIGENTE,
        o ANULADA con un pago INICIADO (CU-09; D-14 de CU-04)."""

    @abstractmethod
    def agregar_boleta(self, boleta: Boleta) -> Boleta:
        """Guarda la boleta y la devuelve con su identificador (CU-08).

        Si el código ya existe, lanza CodigoRepetido sin dañar la transacción abierta.
        """

    @abstractmethod
    def listar_boletas(self, reserva_id: int) -> list[Boleta]:
        """Boletas de la reserva, en orden de emisión (CU-08)."""

    @abstractmethod
    def listar_del_evento_bloqueadas(self, evento_id: int) -> list[Reserva]:
        """Todas las reservas del evento, en orden de identificador y con sus filas bloqueadas
        (CU-04, ADR-006)."""

    @abstractmethod
    def reembolsar_boletas(self, reserva_id: int) -> None:
        """Marca REEMBOLSADA cada boleta EMITIDA de la reserva. No falla si no tiene boletas
        (CU-04, E14)."""


class RepositorioPagos(ABC):
    """Intentos de pago de las reservas (CU-07)."""

    @abstractmethod
    def tiene_pago_activo(self, reserva_id: int) -> bool:
        """Si la reserva tiene un pago INICIADO, PENDIENTE o APROBADO (RN-06)."""

    @abstractmethod
    def agregar(self, pago: Pago) -> Pago:
        """Guarda el intento de pago y lo devuelve con su identificador.

        Si la base rechaza un segundo pago activo de la misma reserva (índice único parcial),
        el adaptador lanza PagoPendiente (ADR-006).
        """

    @abstractmethod
    def obtener(self, pago_id: int) -> Pago | None:
        """Lee el pago sin bloquearlo (CU-10). None si no existe."""

    @abstractmethod
    def obtener_ultimo(self, reserva_id: int) -> Pago | None:
        """El intento de pago más reciente de la reserva, sin bloquearlo (CU-11). None si no
        tiene."""

    @abstractmethod
    def obtener_por_referencia(self, referencia: str) -> Pago | None:
        """El pago con esa referencia de la pasarela, sin bloquearlo (CU-10). None si no hay."""

    @abstractmethod
    def obtener_bloqueado(self, pago_id: int) -> Pago | None:
        """Devuelve el pago y bloquea su fila. None si no existe."""

    @abstractmethod
    def obtener_iniciado_bloqueado(self, reserva_id: int) -> Pago | None:
        """El pago INICIADO de la reserva, con su fila bloqueada. None si no tiene."""

    @abstractmethod
    def obtener_activo_bloqueado(self, reserva_id: int) -> Pago | None:
        """El pago INICIADO, PENDIENTE o APROBADO de la reserva, con su fila bloqueada (CU-04).
        None si no tiene; a lo sumo hay uno (RN-06)."""

    @abstractmethod
    def actualizar(self, pago: Pago) -> None:
        """Guarda el resultado del pago: estado, referencia y motivo."""


class UnidadDeTrabajo(ABC):
    """Frontera de una transacción: se abre con `with`, confirma con `confirmar()` y revierte
    si ocurre una excepción dentro del bloque."""

    @abstractmethod
    def __enter__(self) -> Self:
        """Abre la transacción y entrega la unidad de trabajo con sus repositorios."""

    @abstractmethod
    def __exit__(
        self,
        tipo_excepcion: type[BaseException] | None,
        excepcion: BaseException | None,
        traza: TracebackType | None,
    ) -> None:
        """Cierra la transacción y revierte los cambios no confirmados si hubo una excepción."""

    @abstractmethod
    def confirmar(self) -> None:
        """Confirma los cambios de la transacción."""
