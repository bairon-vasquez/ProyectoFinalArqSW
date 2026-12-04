"""Crea la tabla pago con el índice único parcial de pago activo (T-07-09, CU-07).

Revision: 0003
Anterior: 0002
Fecha: 2026-12-04 18:20:55.908256
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "0003"
down_revision: str | Sequence[str] | None = "0002"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.create_table(
        "pago",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("reserva_id", sa.Integer(), nullable=False),
        sa.Column("monto", sa.Integer(), nullable=False),
        sa.Column(
            "estado",
            sa.Enum(
                "INICIADO",
                "PENDIENTE",
                "APROBADO",
                "RECHAZADO",
                "REEMBOLSADO",
                name="ck_pago_estado",
                native_enum=False,
                create_constraint=True,
            ),
            nullable=False,
        ),
        sa.Column("referencia", sa.String(), nullable=True),
        sa.Column("motivo", sa.String(), nullable=True),
        sa.ForeignKeyConstraint(
            ["reserva_id"],
            ["reserva.id"],
        ),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("referencia"),
    )
    op.create_index(
        "uq_pago_activo_por_reserva",
        "pago",
        ["reserva_id"],
        unique=True,
        postgresql_where=sa.text("estado IN ('INICIADO', 'PENDIENTE', 'APROBADO')"),
    )


def downgrade() -> None:
    op.drop_index(
        "uq_pago_activo_por_reserva",
        table_name="pago",
        postgresql_where=sa.text("estado IN ('INICIADO', 'PENDIENTE', 'APROBADO')"),
    )
    op.drop_table("pago")
