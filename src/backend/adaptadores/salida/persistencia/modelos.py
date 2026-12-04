"""Modelos de SQLAlchemy del adaptador de persistencia (ADR-006).

Los modelos los agregan las tareas de cada caso de uso. Las entidades del dominio no heredan
de esta base: se traducen con mapeadores explícitos.
"""

from datetime import date, time

from sqlalchemy import CheckConstraint, Enum, ForeignKey, Index, UniqueConstraint, text
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship

from nucleo.dominio.evento import EstadoEvento
from nucleo.dominio.pago import EstadoPago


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
    # La llave foránea se declara cuando exista el modelo de la reserva (CU-06).
    reserva_id: Mapped[int]
    monto: Mapped[int]  # COP enteros (S-13)
    # Se guarda el nombre del estado: INICIADO, PENDIENTE, APROBADO, RECHAZADO o REEMBOLSADO.
    estado: Mapped[EstadoPago] = mapped_column(
        Enum(EstadoPago, name="ck_pago_estado", native_enum=False, create_constraint=True)
    )
    referencia: Mapped[str | None] = mapped_column(unique=True)
    motivo: Mapped[str | None]
