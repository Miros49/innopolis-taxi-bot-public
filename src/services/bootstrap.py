from __future__ import annotations

from pathlib import Path

from sqlalchemy.ext.asyncio import AsyncSession

from config import settings
from db import repositories

# /src/services/bootstrap.py -> project root is parents[2]
BASE_DIR = Path(__file__).resolve().parents[2]
DATA_DIR = BASE_DIR / "data"


async def bootstrap_data(session: AsyncSession) -> None:
    await _ensure_admins(session)
    await _ensure_routes(session)
    await _ensure_cars(session)


async def _ensure_admins(session: AsyncSession) -> None:
    for admin_id in settings.admin_ids:
        admin = await repositories.get_admin(session, admin_id)
        if not admin:
            await repositories.add_admin(session, admin_id)


async def _ensure_routes(session: AsyncSession) -> None:
    routes = await repositories.get_routes(session)
    if routes:
        return

    routes_file = DATA_DIR / "routes.txt"
    if not routes_file.exists():
        return

    with routes_file.open("rt", encoding="utf-8") as file:
        # Skip header
        file.readline()
        for line in file:
            parts = line.strip().split(";")
            if len(parts) < 4:
                continue

            departure_point = parts[0]
            arrival_point = parts[1]
            try:
                day_price = int(parts[2])
                night_price = int(parts[3])
            except ValueError:
                continue

            additional_info = parts[4] if len(parts) > 4 and parts[4] else None

            await repositories.create_route(
                session,
                departure_point=departure_point,
                arrival_point=arrival_point,
                price_during_the_day=day_price,
                price_during_the_night=night_price,
                additional_info=additional_info,
            )


async def _ensure_cars(session: AsyncSession) -> None:
    cars = await repositories.get_cars(session)
    if cars:
        return

    cars_file = DATA_DIR / "cars_info.txt"
    if not cars_file.exists():
        return

    with cars_file.open("rt", encoding="utf-8") as file:
        for line in file:
            car_info = line.strip()
            if not car_info:
                continue
            await repositories.add_car(session, car_info=car_info)
