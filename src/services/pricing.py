from __future__ import annotations

import datetime
import math

from config import TAXI_CLASS_MULTIPLIERS, TaxiClass, resolve_taxi_class
from db.models import Route


def parse_time(time_from_user: str) -> datetime.time | None:
    try:
        return datetime.datetime.strptime(time_from_user, "%H:%M").time()
    except ValueError:
        return None


def get_price_for_trip(
    route: Route,
    trip_time: str,
    taxi_class: str | TaxiClass = TaxiClass.ECONOM,
) -> int:
    time_obj = parse_time(trip_time)
    if not time_obj:
        raise ValueError("Invalid time format")

    # Daytime from 06:00 to 22:00 inclusive
    if datetime.time(6, 0) <= time_obj <= datetime.time(22, 0):
        base_price = route.price_during_the_day
    else:
        base_price = route.price_during_the_night

    resolved_taxi_class = resolve_taxi_class(taxi_class)
    multiplier = TAXI_CLASS_MULTIPLIERS[resolved_taxi_class]
    return int(math.ceil(base_price * multiplier))
