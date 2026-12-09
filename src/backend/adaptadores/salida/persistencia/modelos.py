"""Modelos de SQLAlchemy del adaptador de persistencia (ADR-006).

Los modelos los agregan las tareas de cada caso de uso. Las entidades del dominio no heredan
de esta base: se traducen con mapeadores explícitos.
"""

from datetime import date, datetime, time

from sqlalchemy import (
    CheckConstraint,
    DateTime,
    Enum,
    ForeignKey,
    Index,
    String,
    UniqueConstraint,
    text,
)
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship

from nucleo.dominio.comprador import TipoPublico
from nucleo.dominio.evento import EstadoEvento
from nucleo.dominio.pago import EstadoPago
from nucleo.dominio.reserva import (
    LONGITUD_CODIGO,
    MAXIMO_BOLETAS,
    MINIMO_BOLETAS,
    EstadoBoleta,
    EstadoReserva,
)


class Base(DeclarativeBase):
    """Base declarativa común de los modelos."""


class EventoModelo(Base):
    """Fila de un evento; sus localidades se guardan y se borran con él (CU-01)."""

    __tablename__ = "evento"

    id: Mapped[int] = mapped_column(primary_key=True)
    nombre: Mapped[str]
    fecha: Mapped[date]
    hora_inicio: Mapped[time]  # hora de America/Bogota (S-14)
    lugar: Mapped[str]
    # Se guarda el nombre del estado: BORRADOR, PUBLICADO o CANCELADO.
    estado: Mapped[EstadoEvento] = mapped_column(
        Enum(EstadoEvento, name="ck_evento_estado", native_enum=False, create_constraint=True)
    )
    localidades: Mapped[list["LocalidadModelo"]] = relationship(
        cascade="all, delete-orphan", order_by="LocalidadModelo.id"
    )


class LocalidadModelo(Base):
    """Fila de una localidad de un evento (RN-01)."""

    __tablename__ = "localidad"
    __table_args__ = (
        CheckConstraint("aforo > 0", name="ck_localidad_aforo"),
        CheckConstraint("precio > 0", name="ck_localidad_precio"),
        UniqueConstraint("evento_id", "nombre", name="uq_localidad_nombre_por_evento"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    evento_id: Mapped[int] = mapped_column(ForeignKey("evento.id"))
    nombre: Mapped[str]
    aforo: Mapped[int]
    precio: Mapped[int]  # COP enteros (S-13)


class CompradorModelo(Base):
    """Fila de un comprador; el documento lo identifica (S-10) y es la fila que se bloquea."""

    __tablename__ = "comprador"

    documento: Mapped[str] = mapped_column(primary_key=True)
    correo: Mapped[str]
    celular: Mapped[str]


class ReservaModelo(Base):
    """Fila de una reserva de boletas (CU-06)."""

    __tablename__ = "reserva"
    __table_args__ = (
        CheckConstraint(
            f"cantidad BETWEEN {MINIMO_BOLETAS} AND {MAXIMO_BOLETAS}", name="ck_reserva_cantidad"
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    localidad_id: Mapped[int] = mapped_column(ForeignKey("localidad.id"))
    documento: Mapped[str] = mapped_column(ForeignKey("comprador.documento"))
    cantidad: Mapped[int]
    creada_en: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    vence_en: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    # De los enumerados se guarda el nombre.
    tipo_publico: Mapped[TipoPublico] = mapped_column(
        Enum(TipoPublico, name="ck_reserva_tipo_publico", native_enum=False, create_constraint=True)
    )
    con_descuento: Mapped[bool]
    monto: Mapped[int]  # COP enteros (S-13)
    estado: Mapped[EstadoReserva] = mapped_column(
        Enum(EstadoReserva, name="ck_reserva_estado", native_enum=False, create_constraint=True)
    )


class PagoModelo(Base):
    """Fila de un intento de pago (CU-07)."""

    __tablename__ = "pago"
    __table_args__ = (
        # Un solo pago activo por reserva (RN-06, ADR-006).
        Index(
            "uq_pago_activo_por_reserva",
            "reserva_id",
            unique=True,
            postgresql_where=text("estado IN ('INICIADO', 'PENDIENTE', 'APROBADO')"),
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    reserva_id: Mapped[int] = mapped_column(ForeignKey("reserva.id"))
    monto: Mapped[int]  # COP enteros (S-13)
    # Se guarda el nombre del estado: INICIADO, PENDIENTE, APROBADO, RECHAZADO o REEMBOLSADO.
    estado: Mapped[EstadoPago] = mapped_column(
        Enum(EstadoPago, name="ck_pago_estado", native_enum=False, create_constraint=True)
    )
    referencia: Mapped[str | None] = mapped_column(unique=True)
    motivo: Mapped[str | None]


class BoletaModelo(Base):
    """Fila de una boleta emitida (CU-08)."""

    __tablename__ = "boleta"
    # La base impide que se repita un código (RN-08, EAC-07, ADR-006).
    __table_args__ = (UniqueConstraint("codigo", name="uq_boleta_codigo"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    reserva_id: Mapped[int] = mapped_column(ForeignKey("reserva.id"))
    codigo: Mapped[str] = mapped_column(String(LONGITUD_CODIGO))
    # Se guarda el nombre del estado: EMITIDA o REEMBOLSADA.
    estado: Mapped[EstadoBoleta] = mapped_column(
        Enum(EstadoBoleta, name="ck_boleta_estado", native_enum=False, create_constraint=True)
    )
