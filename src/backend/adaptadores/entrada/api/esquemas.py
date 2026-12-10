"""Esquemas Pydantic de la API (ADR-002): el contrato HTTP, traducido a los DTO del núcleo."""

from dataclasses import asdict
from datetime import date, datetime, time
from typing import Annotated, Self

from pydantic import BaseModel, Field, StringConstraints

from nucleo.dominio.evento import EstadoEvento
from nucleo.dominio.pago import EstadoPago
from nucleo.dominio.reserva import EstadoReserva
from nucleo.puertos.entrada.cancelar_evento import ResumenCancelacion
from nucleo.puertos.entrada.consultar_cartelera import EventoEnCartelera
from nucleo.puertos.entrada.consultar_estado_reserva import (
    EstadoDeReserva,
    SolicitudEstadoReserva,
)
from nucleo.puertos.entrada.editar_evento import SolicitudEditarEvento
from nucleo.puertos.entrada.pagar_reserva import ResultadoPagarReserva, SolicitudPagarReserva
from nucleo.puertos.entrada.procesar_confirmacion_pago import ResultadoConfirmacion
from nucleo.puertos.entrada.publicar_evento import EventoPublicado
from nucleo.puertos.entrada.registrar_evento import (
    DatosLocalidad,
    EventoRegistrado,
    SolicitudRegistrarEvento,
)
from nucleo.puertos.entrada.reservar_boletas import ReservaCreada, SolicitudReserva

# Los enteros se guardan como INTEGER de PostgreSQL: un valor mayor no cabe en la base.
ENTERO_MAXIMO = 2_147_483_647
Entero = Annotated[int, Field(ge=-ENTERO_MAXIMO, le=ENTERO_MAXIMO)]

# Un dato en blanco cuenta como no escrito (CU06-E19).
TextoObligatorio = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1)]


class EsquemaError(BaseModel):
    """Forma de toda respuesta de error; la produce errores.py."""

    codigo: str
    mensaje: str


# --- CU-07 Pagar reserva ---


class EsquemaSolicitudPagarReserva(BaseModel):
    reserva_id: Entero

    def a_dto(self) -> SolicitudPagarReserva:
        return SolicitudPagarReserva(reserva_id=self.reserva_id)


class EsquemaResultadoPagarReserva(BaseModel):
    """Resultado del intento: aprobado, rechazado (con su motivo) o pendiente (RN-06)."""

    reserva_id: int
    estado: EstadoPago
    referencia: str | None
    motivo: str | None

    @classmethod
    def desde_dto(cls, resultado: ResultadoPagarReserva) -> Self:
        return cls(
            reserva_id=resultado.reserva_id,
            estado=resultado.estado,
            referencia=resultado.referencia,
            motivo=resultado.motivo,
        )


# --- CU-06 Reservar boletas ---


class EsquemaSolicitudReserva(BaseModel):
    """Solo valida el formato: la cantidad de 1 a 4 la exige el dominio (CU06-E08)."""

    localidad_id: Entero
    cantidad: Entero
    documento: TextoObligatorio
    correo: TextoObligatorio
    celular: TextoObligatorio

    def a_dto(self) -> SolicitudReserva:
        return SolicitudReserva(**self.model_dump())


class EsquemaReservaCreada(BaseModel):
    reserva_id: int
    localidad_id: int
    cantidad: int
    precio_unitario: int
    con_descuento: bool
    monto: int
    vence_en: datetime
    aviso_tarifa_general: bool

    @classmethod
    def desde_dto(cls, reserva: ReservaCreada) -> Self:
        return cls.model_validate(asdict(reserva))


# --- CU-01 Registrar evento ---


class EsquemaLocalidad(BaseModel):
    nombre: str
    aforo: Entero
    precio: Entero


class EsquemaSolicitudEvento(BaseModel):
    """Solo valida el formato: las invariantes del evento las exige el dominio (CU01-E04 a E10)."""

    nombre: str
    fecha: date
    hora_inicio: time
    lugar: str
    localidades: list[EsquemaLocalidad]

    def a_dto(self) -> SolicitudRegistrarEvento:
        return SolicitudRegistrarEvento(
            nombre=self.nombre,
            fecha=self.fecha,
            hora_inicio=self.hora_inicio,
            lugar=self.lugar,
            localidades=tuple(DatosLocalidad(**loc.model_dump()) for loc in self.localidades),
        )

    def a_dto_edicion(self, evento_id: int) -> SolicitudEditarEvento:
        """La edición (CU-02) envía el evento completo, con la misma forma del registro."""
        return SolicitudEditarEvento(
            evento_id=evento_id,
            nombre=self.nombre,
            fecha=self.fecha,
            hora_inicio=self.hora_inicio,
            lugar=self.lugar,
            localidades=tuple(DatosLocalidad(**loc.model_dump()) for loc in self.localidades),
        )


class EsquemaLocalidadRegistrada(EsquemaLocalidad):
    id: int


class EsquemaEventoRegistrado(BaseModel):
    id: int
    nombre: str
    fecha: date
    hora_inicio: time
    lugar: str
    estado: EstadoEvento
    localidades: list[EsquemaLocalidadRegistrada]

    @classmethod
    def desde_dto(cls, evento: EventoRegistrado) -> Self:
        return cls.model_validate(asdict(evento))


# --- CU-03 Publicar evento ---


class EsquemaEventoPublicado(BaseModel):
    """El evento publicado, y también cada elemento de las listas de borradores (CU-03) y de
    publicados (CU-04)."""

    id: int
    nombre: str
    fecha: date
    hora_inicio: time
    lugar: str
    estado: EstadoEvento
    localidades: list[EsquemaLocalidadRegistrada]

    @classmethod
    def desde_dto(cls, evento: EventoPublicado) -> Self:
        return cls.model_validate(asdict(evento))


# --- CU-05 Consultar cartelera ---


class EsquemaLocalidadEnCartelera(BaseModel):
    """El id es el localidad_id con el que se reserva (CU-06)."""

    id: int
    nombre: str
    precio: int
    cupo_disponible: int


class EsquemaEventoEnCartelera(BaseModel):
    id: int
    nombre: str
    fecha: date
    hora_inicio: time
    lugar: str
    localidades: list[EsquemaLocalidadEnCartelera]

    @classmethod
    def desde_dto(cls, evento: EventoEnCartelera) -> Self:
        return cls.model_validate(asdict(evento))


# --- CU-10 Procesar la confirmación de la pasarela ---


class EsquemaResultadoConfirmacion(BaseModel):
    """Cómo quedó el pago. La notificación entra en el formato de cada pasarela, sin esquema."""

    reserva_id: int
    estado: EstadoPago
    referencia: str
    motivo: str | None = None

    @classmethod
    def desde_dto(cls, resultado: ResultadoConfirmacion) -> Self:
        return cls.model_validate(asdict(resultado))


# --- CU-04 Cancelar evento ---


class EsquemaReembolso(BaseModel):
    documento: str
    monto: int
    referencia: str


class EsquemaResumenCancelacion(BaseModel):
    """Lo que ve el organizador al terminar. Los reembolsos y avisos fallidos hay que atenderlos
    a mano; avisos_fallidos trae el documento de cada comprador sin avisar."""

    evento_id: int
    nombre: str
    estado: EstadoEvento
    reservas_anuladas: int
    reembolsos_hechos: list[EsquemaReembolso]
    reembolsos_fallidos: list[EsquemaReembolso]
    avisos_fallidos: list[str]

    @classmethod
    def desde_dto(cls, resumen: ResumenCancelacion) -> Self:
        return cls.model_validate(asdict(resumen))


# --- CU-11 Consultar el estado de la reserva y del pago ---


class EsquemaSolicitudEstadoReserva(BaseModel):
    reserva_id: Entero
    documento: TextoObligatorio

    def a_dto(self) -> SolicitudEstadoReserva:
        return SolicitudEstadoReserva(**self.model_dump())


class EsquemaUltimoPago(BaseModel):
    estado: EstadoPago
    referencia: str | None
    motivo: str | None


class EsquemaEstadoDeReserva(BaseModel):
    """pago es null si la reserva todavía no tiene ninguno."""

    reserva_id: int
    evento: str
    fecha: date
    hora_inicio: time
    localidad: str
    cantidad: int
    monto: int
    estado: EstadoReserva
    vence_en: datetime
    pago: EsquemaUltimoPago | None

    @classmethod
    def desde_dto(cls, estado: EstadoDeReserva) -> Self:
        return cls.model_validate(asdict(estado))
