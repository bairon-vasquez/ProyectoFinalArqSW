"""Modelos de SQLAlchemy del adaptador de persistencia (ADR-006).

Los modelos los agregan las tareas de cada caso de uso. Las entidades del dominio no heredan
de esta base: se traducen con mapeadores explícitos.
"""

from sqlalchemy import Enum, Index, text
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column

from nucleo.dominio.pago import EstadoPago


class Base(DeclarativeBase):
    """Base declarativa común de los modelos."""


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
