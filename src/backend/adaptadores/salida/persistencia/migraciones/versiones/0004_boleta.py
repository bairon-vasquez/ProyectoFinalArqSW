"""Crea la tabla boleta con el código único (T-08-09, CU-08).

Revision: 0004
Anterior: 0003
Fecha: 2026-12-08 20:19:14.981845
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "0004"
down_revision: str | Sequence[str] | None = "0003"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.create_table(
        "boleta",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("reserva_id", sa.Integer(), nullable=False),
        sa.Column("codigo", sa.String(length=16), nullable=False),
        sa.Column(
            "estado",
            sa.Enum(
                "EMITIDA",
                "REEMBOLSADA",
                name="ck_boleta_estado",
                native_enum=False,
                create_constraint=True,
            ),
            nullable=False,
        ),
        sa.ForeignKeyConstraint(
            ["reserva_id"],
            ["reserva.id"],
        ),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("codigo", name="uq_boleta_codigo"),
    )


def downgrade() -> None:
    op.drop_table("boleta")
