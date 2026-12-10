"""initial schema

Revision ID: 20260123_0001
Revises: 
Create Date: 2026-01-23 00:00:00

"""
from alembic import op
import sqlalchemy as sa

# revision identifiers, used by Alembic.
revision = "20260123_0001"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "admins",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("telegram_id", sa.Integer(), nullable=False),
        sa.Column("additional_column", sa.Integer(), nullable=True),
        sa.Column("date_of_registration", sa.DateTime(), nullable=False),
    )

    op.create_table(
        "clients",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("telegram_id", sa.Integer(), nullable=False, unique=True),
        sa.Column("language", sa.Integer(), nullable=False),
        sa.Column("phone_number", sa.String(), nullable=True),
        sa.Column("date_of_registration", sa.Date(), nullable=False),
    )

    op.create_table(
        "routes",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("departure_point", sa.String(), nullable=False),
        sa.Column("arrival_point", sa.String(), nullable=False),
        sa.Column("price_during_the_day", sa.Integer(), nullable=False),
        sa.Column("price_during_the_night", sa.Integer(), nullable=False),
        sa.Column("additional_info", sa.String(), nullable=True),
        sa.Column("state", sa.Integer(), nullable=False),
    )

    op.create_table(
        "cars",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("car_info", sa.String(), nullable=False),
        sa.Column("state", sa.Integer(), nullable=False),
    )

    op.create_table(
        "trips",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("client_id", sa.Integer(), sa.ForeignKey("clients.telegram_id"), nullable=False),
        sa.Column("departure_point", sa.String(), nullable=False),
        sa.Column("arrival_point", sa.String(), nullable=False),
        sa.Column("date", sa.String(), nullable=False),
        sa.Column("time", sa.String(), nullable=False),
        sa.Column("additional_info", sa.String(), nullable=True),
        sa.Column("price", sa.Integer(), nullable=True),
        sa.Column("phone_number", sa.String(), nullable=False),
        sa.Column("creation_date", sa.Date(), nullable=False),
        sa.Column("state", sa.Integer(), nullable=False),
        sa.Column("car_id", sa.Integer(), sa.ForeignKey("cars.id"), nullable=True),
    )

    op.create_table(
        "responses",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("trip_id", sa.Integer(), nullable=False),
        sa.Column("driver_id", sa.Integer(), nullable=False),
        sa.Column("response_type", sa.Integer(), nullable=False),
    )


def downgrade() -> None:
    op.drop_table("responses")
    op.drop_table("trips")
    op.drop_table("cars")
    op.drop_table("routes")
    op.drop_table("clients")
    op.drop_table("admins")
