from __future__ import annotations

from datetime import date, datetime
from typing import Optional

from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from config import CarState, Languages, RouteState, TaxiClass, TripState, resolve_taxi_class
from db.models import Admin, Car, Client, Response, Route, Trip


# Trips
async def create_trip(
    session: AsyncSession,
    *,
    client_id: int,
    departure_point: str,
    arrival_point: str,
    trip_date: str,
    time: str,
    phone_number: str,
    additional_info: str | None = None,
    price: int | None = None,
    taxi_class: str = TaxiClass.ECONOM,
) -> Trip:
    resolved_taxi_class = resolve_taxi_class(taxi_class)
    trip = Trip(
        departure_point=departure_point,
        arrival_point=arrival_point,
        time=time,
        additional_info=additional_info,
        client_id=client_id,
        creation_date=date.today(),
        price=price,
        state=TripState.WAIT_FOR_CAR_ASSIGN,
        phone_number=phone_number,
        date=trip_date,
        taxi_class=resolved_taxi_class.value,
    )
    session.add(trip)
    await session.commit()
    await session.refresh(trip)
    return trip


async def update_trip(session: AsyncSession, trip_id: int, **values) -> None:
    await session.execute(update(Trip).where(Trip.id == trip_id).values(**values))
    await session.commit()


async def get_trip(session: AsyncSession, trip_id: int) -> Optional[Trip]:
    result = await session.execute(
        select(Trip)
        .where(Trip.id == trip_id)
        .options(selectinload(Trip.car))
    )
    return result.scalar_one_or_none()


async def get_trips(session: AsyncSession) -> list[Trip]:
    result = await session.execute(select(Trip).order_by(Trip.id.desc()))
    return list(result.scalars().all())


async def get_trips_by_state(session: AsyncSession, state: int) -> list[Trip]:
    result = await session.execute(select(Trip).where(Trip.state == state).order_by(Trip.id.desc()))
    return list(result.scalars().all())


async def get_trips_filtered(
    session: AsyncSession,
    *,
    state: int | None = None,
    taxi_class: str | None = None,
) -> list[Trip]:
    stmt = select(Trip)
    if state is not None:
        stmt = stmt.where(Trip.state == state)
    if taxi_class is not None:
        resolved_taxi_class = resolve_taxi_class(taxi_class)
        stmt = stmt.where(Trip.taxi_class == resolved_taxi_class.value)

    result = await session.execute(stmt.order_by(Trip.id.desc()))
    return list(result.scalars().all())


# Responses
async def create_response(
    session: AsyncSession,
    trip_id: int,
    driver_id: int,
    response_type: int,
) -> Response:
    response = Response(trip_id=trip_id, driver_id=driver_id, response_type=response_type)
    session.add(response)
    await session.commit()
    await session.refresh(response)
    return response


async def get_response_for_trip(
    session: AsyncSession,
    trip_id: int,
    driver_id: int,
) -> Optional[Response]:
    result = await session.execute(
        select(Response).where(Response.trip_id == trip_id, Response.driver_id == driver_id)
    )
    return result.scalar_one_or_none()


# Clients
async def add_client(session: AsyncSession, telegram_id: int) -> Client:
    client = Client(
        telegram_id=telegram_id,
        date_of_registration=date.today(),
        language=Languages.ENG,
    )
    session.add(client)
    await session.commit()
    await session.refresh(client)
    return client


async def get_client(session: AsyncSession, telegram_id: int) -> Optional[Client]:
    result = await session.execute(select(Client).where(Client.telegram_id == telegram_id))
    return result.scalar_one_or_none()


async def edit_client_language(session: AsyncSession, telegram_id: int, new_language: int) -> None:
    await session.execute(
        update(Client).where(Client.telegram_id == telegram_id).values(language=new_language)
    )
    await session.commit()


async def edit_client_phone_number(
    session: AsyncSession,
    telegram_id: int,
    phone_number: str,
) -> None:
    await session.execute(
        update(Client).where(Client.telegram_id == telegram_id).values(phone_number=phone_number)
    )
    await session.commit()


async def get_client_language(session: AsyncSession, telegram_id: int) -> int:
    result = await session.execute(select(Client.language).where(Client.telegram_id == telegram_id))
    language = result.scalar_one_or_none()
    return language if language is not None else Languages.ENG


async def get_clients_telegram_ids(session: AsyncSession) -> list[int]:
    result = await session.execute(select(Client.telegram_id))
    return [row[0] for row in result.all()]


# Routes
async def create_route(
    session: AsyncSession,
    *,
    departure_point: str,
    arrival_point: str,
    price_during_the_day: int,
    price_during_the_night: int,
    additional_info: str | None = None,
) -> Route:
    route = Route(
        departure_point=departure_point,
        arrival_point=arrival_point,
        price_during_the_day=price_during_the_day,
        price_during_the_night=price_during_the_night,
        additional_info=additional_info or None,
    )
    session.add(route)
    await session.commit()
    await session.refresh(route)
    return route


async def get_routes(session: AsyncSession) -> list[Route]:
    result = await session.execute(select(Route).where(Route.state == RouteState.ACTIVE))
    return list(result.scalars().all())


async def get_route(session: AsyncSession, route_id: int) -> Optional[Route]:
    result = await session.execute(select(Route).where(Route.id == route_id))
    return result.scalar_one_or_none()


async def edit_route_active_state(session: AsyncSession, route_id: int, new_state: int) -> None:
    await session.execute(update(Route).where(Route.id == route_id).values(state=new_state))
    await session.commit()


async def edit_price_during_the_day(session: AsyncSession, route_id: int, new_price: int) -> None:
    await session.execute(
        update(Route).where(Route.id == route_id).values(price_during_the_day=new_price)
    )
    await session.commit()


async def edit_price_during_the_night(session: AsyncSession, route_id: int, new_price: int) -> None:
    await session.execute(
        update(Route).where(Route.id == route_id).values(price_during_the_night=new_price)
    )
    await session.commit()


# Cars
async def add_car(
    session: AsyncSession,
    car_info: str,
    taxi_class: str = TaxiClass.ECONOM,
) -> Car:
    resolved_taxi_class = resolve_taxi_class(taxi_class)
    car = Car(car_info=car_info, taxi_class=resolved_taxi_class.value)
    session.add(car)
    await session.commit()
    await session.refresh(car)
    return car


async def get_cars(session: AsyncSession, taxi_class: str | None = None) -> list[Car]:
    stmt = select(Car).where(Car.state == CarState.ACTIVE)
    if taxi_class is not None:
        resolved_taxi_class = resolve_taxi_class(taxi_class)
        stmt = stmt.where(Car.taxi_class == resolved_taxi_class.value)

    result = await session.execute(stmt)
    return list(result.scalars().all())


async def get_car(session: AsyncSession, car_id: int) -> Optional[Car]:
    result = await session.execute(select(Car).where(Car.id == car_id))
    return result.scalar_one_or_none()


async def get_cars_info(session: AsyncSession) -> list[str]:
    result = await session.execute(select(Car.car_info))
    return [row[0] for row in result.all()]


async def get_active_cars_info(session: AsyncSession) -> list[str]:
    result = await session.execute(select(Car.car_info).where(Car.state == CarState.ACTIVE))
    return [row[0] for row in result.all()]


async def delete_car(session: AsyncSession, car_info: str) -> None:
    await session.execute(
        update(Car).where(Car.car_info == car_info).values(state=CarState.DELETED)
    )
    await session.commit()


# Admins
async def get_admins(session: AsyncSession) -> list[Admin]:
    result = await session.execute(select(Admin))
    return list(result.scalars().all())


async def add_admin(session: AsyncSession, telegram_id: int) -> Admin:
    admin = Admin(telegram_id=telegram_id, date_of_registration=datetime.now())
    session.add(admin)
    await session.commit()
    await session.refresh(admin)
    return admin


async def get_admin(session: AsyncSession, telegram_id: int) -> Optional[Admin]:
    result = await session.execute(select(Admin).where(Admin.telegram_id == telegram_id))
    return result.scalar_one_or_none()


async def set_admin_additional_column(session: AsyncSession, telegram_id: int, value: int) -> None:
    await session.execute(
        update(Admin).where(Admin.telegram_id == telegram_id).values(additional_column=value)
    )
    await session.commit()
