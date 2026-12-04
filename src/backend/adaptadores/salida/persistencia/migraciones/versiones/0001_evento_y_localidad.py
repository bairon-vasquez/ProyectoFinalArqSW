"""Crea las tablas evento y localidad (T-01-02, CU-01). Primera migración de la cadena.

Revision: 0001
Anterior: ninguna
Fecha: 2026-12-04 17:25:00.452741
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "0001"
down_revision: str | Sequence[str] | None = None
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.create_table(
        "evento",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("nombre", sa.String(), nullable=False),
        sa.Column("fecha", sa.Date(), nullable=False),
        sa.Column("hora_inicio", sa.Time(), nullable=False),
        sa.Column("lugar", sa.String(), nullable=False),
        sa.Column(
            "estado",
            sa.Enum(
                "BORRADOR",
                "PUBLICADO",
                "CANCELADO",
                name="ck_evento_estado",
                native_enum=False,
                create_constraint=True,
            ),
            nullable=False,
        ),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_table(
        "localidad",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("evento_id", sa.Integer(), nullable=False),
        sa.Column("nombre", sa.String(), nullable=False),
        sa.Column("aforo", sa.Integer(), nullable=False),
        sa.Column("precio", sa.Integer(), nullable=False),
        sa.CheckConstraint("aforo > 0", name="ck_localidad_aforo"),
        sa.CheckConstraint("precio > 0", name="ck_localidad_precio"),
        sa.ForeignKeyConstraint(
            ["evento_id"],
            ["evento.id"],
        ),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("evento_id", "nombre", name="uq_localidad_nombre_por_evento"),
    )


def downgrade() -> None:
    op.drop_table("localidad")
    op.drop_table("evento")
