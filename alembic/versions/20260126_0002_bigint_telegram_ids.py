"""use bigint for telegram ids

Revision ID: 20260126_0002
Revises: 20260123_0001
Create Date: 2026-01-26 00:00:00

"""

from alembic import op
import sqlalchemy as sa

# revision identifiers, used by Alembic.
revision = "20260126_0002"
down_revision = "20260123_0001"
branch_labels = None
depends_on = None


def upgrade() -> None:
    # trips.client_id references clients.telegram_id, so drop FK before altering types.
    op.drop_constraint("trips_client_id_fkey", "trips", type_="foreignkey")

    op.alter_column(
        "admins",
        "telegram_id",
        existing_type=sa.Integer(),
        type_=sa.BigInteger(),
        existing_nullable=False,
    )

    op.alter_column(
        "clients",
        "telegram_id",
        existing_type=sa.Integer(),
        type_=sa.BigInteger(),
        existing_nullable=False,
    )

    op.alter_column(
        "trips",
        "client_id",
        existing_type=sa.Integer(),
        type_=sa.BigInteger(),
        existing_nullable=False,
    )

    op.alter_column(
        "responses",
        "driver_id",
        existing_type=sa.Integer(),
        type_=sa.BigInteger(),
        existing_nullable=False,
    )

    op.create_foreign_key(
        "trips_client_id_fkey",
        "trips",
        "clients",
        ["client_id"],
        ["telegram_id"],
    )


def downgrade() -> None:
    op.drop_constraint("trips_client_id_fkey", "trips", type_="foreignkey")

    op.alter_column(
        "responses",
        "driver_id",
        existing_type=sa.BigInteger(),
        type_=sa.Integer(),
        existing_nullable=False,
    )

    op.alter_column(
        "trips",
        "client_id",
        existing_type=sa.BigInteger(),
        type_=sa.Integer(),
        existing_nullable=False,
    )

    op.alter_column(
        "clients",
        "telegram_id",
        existing_type=sa.BigInteger(),
        type_=sa.Integer(),
        existing_nullable=False,
    )

    op.alter_column(
        "admins",
        "telegram_id",
        existing_type=sa.BigInteger(),
        type_=sa.Integer(),
        existing_nullable=False,
    )

    op.create_foreign_key(
        "trips_client_id_fkey",
        "trips",
        "clients",
        ["client_id"],
        ["telegram_id"],
    )
