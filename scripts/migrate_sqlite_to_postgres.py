from __future__ import annotations

import asyncio
import os
import sqlite3
import sys
from datetime import date, datetime, time
from pathlib import Path

import asyncpg

BASE_DIR = Path(__file__).resolve().parents[1]
SRC_DIR = BASE_DIR / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from config import settings  # noqa: E402

DEFAULT_SQLITE_PATH = BASE_DIR / "data" / "legacy_database.db"
SQLITE_PATH = Path(os.environ.get("SQLITE_PATH", DEFAULT_SQLITE_PATH))

TABLES = ["admins", "clients", "routes", "cars", "trips", "responses"]


def normalize_pg_dsn(dsn: str) -> str:
    return dsn.replace("postgresql+asyncpg://", "postgresql://")


def fetch_table_data(cursor: sqlite3.Cursor, table: str):
    cursor.execute(f"PRAGMA table_info({table})")
    columns = [row[1] for row in cursor.fetchall()]

    cursor.execute(f"SELECT * FROM {table}")
    rows = cursor.fetchall()

    return columns, rows


async def copy_table(pg_conn: asyncpg.Connection, table: str, columns, rows) -> None:
    if not rows:
        return

    placeholders = ", ".join([f"${i}" for i in range(1, len(columns) + 1)])
    column_list = ", ".join([f'\"{col}\"' for col in columns])
    # Make the script re-runnable after a partial migration:
    # if some rows are already present, skip them instead of failing.
    insert_sql = (
        f"INSERT INTO {table} ({column_list}) VALUES ({placeholders}) "
        "ON CONFLICT DO NOTHING"
    )

    column_types = await get_pg_column_types(pg_conn, table)
    converted_rows = [
        tuple(
            convert_value(
                row[idx],
                column_types.get(columns[idx]),
                table=table,
                column=columns[idx],
            )
            for idx in range(len(columns))
        )
        for row in rows
    ]

    async with pg_conn.transaction():
        if table == "trips":
            # Legacy DBs sometimes contain trips for users that are missing from `clients`.
            # Create placeholder clients so FK trips.client_id -> clients.telegram_id is satisfied.
            await ensure_trip_clients(pg_conn, columns, converted_rows)
            # Legacy databases can reference cars that no longer exist.
            # A null car_id preserves the trip and satisfies the foreign key.
            converted_rows = await null_missing_trip_car_ids(pg_conn, columns, converted_rows)

        await pg_conn.executemany(insert_sql, converted_rows)

        if "id" in columns:
            await pg_conn.execute(
                "SELECT setval(pg_get_serial_sequence($1, $2), (SELECT COALESCE(MAX(id), 1) FROM "
                + table
                + "))",
                table,
                "id",
            )


async def get_pg_column_types(pg_conn: asyncpg.Connection, table: str) -> dict[str, str]:
    records = await pg_conn.fetch(
        """
        SELECT column_name, data_type
        FROM information_schema.columns
        WHERE table_schema = 'public' AND table_name = $1
        """,
        table,
    )
    return {record["column_name"]: record["data_type"] for record in records}


async def ensure_trip_clients(
    pg_conn: asyncpg.Connection, columns: list[str], rows: list[tuple]
) -> None:
    if "client_id" not in columns:
        return

    idx_client = columns.index("client_id")
    idx_phone = columns.index("phone_number") if "phone_number" in columns else None
    idx_creation = columns.index("creation_date") if "creation_date" in columns else None

    # telegram_id -> (phone, registration_date)
    candidates: dict[int, tuple[str | None, date]] = {}
    for row in rows:
        client_id = row[idx_client]
        if client_id is None:
            continue
        if not isinstance(client_id, int):
            # Unexpected type; let the main insert fail with a clear error instead of guessing.
            continue

        phone = row[idx_phone] if idx_phone is not None else None
        reg_date = row[idx_creation] if idx_creation is not None else None
        if isinstance(reg_date, datetime):
            reg_date = reg_date.date()
        if reg_date is None:
            reg_date = date.today()

        candidates.setdefault(client_id, (phone, reg_date))

    if not candidates:
        return

    ids = list(candidates.keys())
    existing = await pg_conn.fetch(
        "SELECT telegram_id FROM clients WHERE telegram_id = ANY($1::bigint[])",
        ids,
    )
    existing_ids = {record["telegram_id"] for record in existing}
    missing = [telegram_id for telegram_id in ids if telegram_id not in existing_ids]
    if not missing:
        return

    rows_to_insert = [
        (telegram_id, 0, candidates[telegram_id][0], candidates[telegram_id][1])
        for telegram_id in missing
    ]
    await pg_conn.executemany(
        """
        INSERT INTO clients (telegram_id, language, phone_number, date_of_registration)
        VALUES ($1, $2, $3, $4)
        ON CONFLICT (telegram_id) DO NOTHING
        """,
        rows_to_insert,
    )
    print(f"  + created placeholder clients: {len(missing)}")


async def null_missing_trip_car_ids(
    pg_conn: asyncpg.Connection, columns: list[str], rows: list[tuple]
) -> list[tuple]:
    if "car_id" not in columns:
        return rows

    idx_car = columns.index("car_id")
    car_ids = sorted({row[idx_car] for row in rows if row[idx_car] is not None})
    if not car_ids:
        return rows

    existing = await pg_conn.fetch(
        "SELECT id FROM cars WHERE id = ANY($1::int[])",
        car_ids,
    )
    existing_ids = {record["id"] for record in existing}

    fixed: list[tuple] = []
    nulled = 0
    for row in rows:
        car_id = row[idx_car]
        if car_id is not None and car_id not in existing_ids:
            row_list = list(row)
            row_list[idx_car] = None
            fixed.append(tuple(row_list))
            nulled += 1
        else:
            fixed.append(row)

    if nulled:
        print(f"  ~ nulled unknown car_id in trips: {nulled}")

    return fixed


def convert_value(value, data_type: str | None, *, table: str, column: str):
    if value is None or data_type is None:
        return value

    if isinstance(value, (datetime, date, time)):
        return value

    data_type = data_type.lower()

    # asyncpg is strict about numeric types as well.
    if data_type in ("smallint", "integer", "bigint"):
        if isinstance(value, str):
            stripped = value.strip()
            if stripped.startswith("+"):
                stripped = stripped[1:]
            is_int = stripped.lstrip("-").isdigit()
            if is_int:
                value = int(stripped)
            else:
                return value

        if isinstance(value, int):
            validate_int_range(value, data_type, table=table, column=column)
        return value

    if not isinstance(value, str):
        return value

    if data_type == "date":
        return parse_date(value)

    if "timestamp" in data_type:
        return parse_datetime(value)

    if data_type == "time without time zone" or data_type == "time with time zone":
        return parse_time(value)

    return value


def validate_int_range(value: int, data_type: str, *, table: str, column: str) -> None:
    if data_type == "smallint":
        min_v, max_v = -32768, 32767
    elif data_type == "integer":
        min_v, max_v = -2147483648, 2147483647
    elif data_type == "bigint":
        min_v, max_v = -9223372036854775808, 9223372036854775807
    else:
        return

    if not (min_v <= value <= max_v):
        raise ValueError(
            f"Value out of range for PostgreSQL {data_type}: {value} "
            f"(table={table}, column={column}). "
            "Most likely you need BIGINT for telegram ids; run `alembic upgrade head`."
        )


def parse_datetime(value: str) -> datetime:
    try:
        return datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        pass

    for fmt in ("%Y-%m-%d %H:%M:%S.%f", "%Y-%m-%d %H:%M:%S"):
        try:
            return datetime.strptime(value, fmt)
        except ValueError:
            continue

    raise ValueError(f"Unrecognized datetime format: {value}")


def parse_date(value: str) -> date:
    try:
        return date.fromisoformat(value)
    except ValueError:
        pass

    try:
        return datetime.fromisoformat(value.replace("Z", "+00:00")).date()
    except ValueError:
        pass

    for fmt in ("%Y-%m-%d %H:%M:%S.%f", "%Y-%m-%d %H:%M:%S"):
        try:
            return datetime.strptime(value, fmt).date()
        except ValueError:
            continue

    raise ValueError(f"Unrecognized date format: {value}")


def parse_time(value: str) -> time:
    try:
        return time.fromisoformat(value)
    except ValueError:
        pass

    for fmt in ("%H:%M:%S.%f", "%H:%M:%S", "%H:%M"):
        try:
            return datetime.strptime(value, fmt).time()
        except ValueError:
            continue

    raise ValueError(f"Unrecognized time format: {value}")


async def main() -> None:
    if not SQLITE_PATH.exists():
        raise SystemExit(f"SQLite database not found: {SQLITE_PATH}")

    sqlite_conn = sqlite3.connect(SQLITE_PATH)
    sqlite_conn.row_factory = sqlite3.Row
    cursor = sqlite_conn.cursor()

    pg_dsn = normalize_pg_dsn(settings.database_dsn)
    pg_conn = await asyncpg.connect(pg_dsn)

    try:
        for table in TABLES:
            columns, rows = fetch_table_data(cursor, table)
            if not columns:
                continue
            print(f"Migrating {table}: {len(rows)} rows")
            # sqlite3.Row -> tuple
            values = [tuple(row[col] for col in columns) for row in rows]
            await copy_table(pg_conn, table, columns, values)
    finally:
        await pg_conn.close()
        sqlite_conn.close()


if __name__ == "__main__":
    asyncio.run(main())
