from __future__ import annotations

from typing import Optional

from rapidfuzz import fuzz
from sqlalchemy.ext.asyncio import AsyncSession

from db import repositories
from db.models import Route


def check_points(first_point: str, second_point: str) -> bool:
    # 80 - similarity threshold for matching
    return fuzz.WRatio(first_point, second_point) > 80


async def find_route(
    session: AsyncSession, departure_point: str, arrival_point: str
) -> Optional[Route]:
    routes = await repositories.get_routes(session)
    for route in routes:
        if (
            check_points(route.departure_point, departure_point)
            and check_points(route.arrival_point, arrival_point)
        ) or (
            check_points(route.arrival_point, departure_point)
            and check_points(route.departure_point, arrival_point)
        ):
            return route
    return None
