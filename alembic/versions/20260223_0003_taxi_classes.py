"""add taxi classes to cars and trips

Revision ID: 20260223_0003
Revises: 20260126_0002
Create Date: 2026-02-23 00:00:00

"""

import sqlalchemy as sa

from alembic import op

# revision identifiers, used by Alembic.
revision = "20260223_0003"
down_revision = "20260126_0002"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column(
        "cars",
        sa.Column("taxi_class", sa.String(), nullable=False, server_default="econom"),
    )
    op.add_column(
        "trips",
        sa.Column("taxi_class", sa.String(), nullable=False, server_default="econom"),
    )


def downgrade() -> None:
    op.drop_column("trips", "taxi_class")
    op.drop_column("cars", "taxi_class")

