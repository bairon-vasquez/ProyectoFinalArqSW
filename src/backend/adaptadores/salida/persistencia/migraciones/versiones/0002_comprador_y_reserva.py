"""Crea las tablas comprador y reserva, con el CHECK de 1 a 4 boletas (T-06-10, CU-06).

Revision: 0002
Anterior: 0001
Fecha: 2026-12-04 18:03:56.732764
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "0002"
down_revision: str | Sequence[str] | None = "0001"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.create_table(
        "comprador",
        sa.Column("documento", sa.String(), nullable=False),
        sa.Column("correo", sa.String(), nullable=False),
        sa.Column("celular", sa.String(), nullable=False),
        sa.PrimaryKeyConstraint("documento"),
    )
    op.create_table(
        "reserva",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("localidad_id", sa.Integer(), nullable=False),
        sa.Column("documento", sa.String(), nullable=False),
        sa.Column("cantidad", sa.Integer(), nullable=False),
        sa.Column("creada_en", sa.DateTime(timezone=True), nullable=False),
        sa.Column("vence_en", sa.DateTime(timezone=True), nullable=False),
        sa.Column(
            "tipo_publico",
            sa.Enum(
                "ESTUDIANTE",
                "EGRESADO",
                "AMBOS",
                "NINGUNO",
                name="ck_reserva_tipo_publico",
                native_enum=False,
                create_constraint=True,
            ),
            nullable=False,
        ),
        sa.Column("con_descuento", sa.Boolean(), nullable=False),
        sa.Column("monto", sa.Integer(), nullable=False),
        sa.Column(
            "estado",
            sa.Enum(
                "VIGENTE",
                "CONFIRMADA",
                "VENCIDA",
                "ANULADA",
                name="ck_reserva_estado",
                native_enum=False,
                create_constraint=True,
            ),
            nullable=False,
        ),
        sa.CheckConstraint("cantidad BETWEEN 1 AND 4", name="ck_reserva_cantidad"),
        sa.ForeignKeyConstraint(
            ["documento"],
            ["comprador.documento"],
        ),
        sa.ForeignKeyConstraint(
            ["localidad_id"],
            ["localidad.id"],
        ),
        sa.PrimaryKeyConstraint("id"),
    )


def downgrade() -> None:
    op.drop_table("reserva")
    op.drop_table("comprador")
