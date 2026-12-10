from __future__ import annotations

from datetime import date, datetime
from typing import Optional

from sqlalchemy import BigInteger, Date, DateTime, ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from config import CarState, Languages, RouteState, TaxiClass, TripState
from db.base import Base


class Admin(Base):
    __tablename__ = "admins"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    telegram_id: Mapped[int] = mapped_column(BigInteger, nullable=False)
    additional_column: Mapped[Optional[int]] = mapped_column(Integer)
    date_of_registration: Mapped[datetime] = mapped_column(DateTime, nullable=False)


class Response(Base):
    __tablename__ = "responses"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    trip_id: Mapped[int] = mapped_column(Integer, nullable=False)
    driver_id: Mapped[int] = mapped_column(BigInteger, nullable=False)
    response_type: Mapped[int] = mapped_column(Integer, nullable=False)


class Client(Base):
    __tablename__ = "clients"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    telegram_id: Mapped[int] = mapped_column(BigInteger, unique=True, nullable=False)
    language: Mapped[int] = mapped_column(Integer, default=Languages.ENG, nullable=False)
    phone_number: Mapped[Optional[str]] = mapped_column(String)
    date_of_registration: Mapped[date] = mapped_column(Date, nullable=False)

    trips: Mapped[list["Trip"]] = relationship("Trip", back_populates="client")


class Trip(Base):
    __tablename__ = "trips"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    client_id: Mapped[int] = mapped_column(
        BigInteger,
        ForeignKey("clients.telegram_id"),
        nullable=False,
    )
    departure_point: Mapped[str] = mapped_column(String, nullable=False)
    arrival_point: Mapped[str] = mapped_column(String, nullable=False)
    date: Mapped[str] = mapped_column(String, nullable=False)
    time: Mapped[str] = mapped_column(String, nullable=False)
    additional_info: Mapped[Optional[str]] = mapped_column(String)
    price: Mapped[Optional[int]] = mapped_column(Integer)
    phone_number: Mapped[str] = mapped_column(String, nullable=False)
    creation_date: Mapped[date] = mapped_column(Date, nullable=False)
    state: Mapped[int] = mapped_column(
        Integer,
        default=TripState.WAIT_FOR_CAR_ASSIGN,
        nullable=False,
    )
    taxi_class: Mapped[str] = mapped_column(String, default=TaxiClass.ECONOM, nullable=False)
    car_id: Mapped[Optional[int]] = mapped_column(ForeignKey("cars.id"))

    client: Mapped[Client] = relationship("Client", back_populates="trips")
    car: Mapped[Optional["Car"]] = relationship("Car", back_populates="trips")


class Route(Base):
    __tablename__ = "routes"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    departure_point: Mapped[str] = mapped_column(String, nullable=False)
    arrival_point: Mapped[str] = mapped_column(String, nullable=False)
    price_during_the_day: Mapped[int] = mapped_column(Integer, nullable=False)
    price_during_the_night: Mapped[int] = mapped_column(Integer, nullable=False)
    additional_info: Mapped[Optional[str]] = mapped_column(String)
    state: Mapped[int] = mapped_column(Integer, default=RouteState.ACTIVE, nullable=False)


class Car(Base):
    __tablename__ = "cars"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    car_info: Mapped[str] = mapped_column(String, nullable=False)
    state: Mapped[int] = mapped_column(Integer, default=CarState.ACTIVE, nullable=False)
    taxi_class: Mapped[str] = mapped_column(String, default=TaxiClass.ECONOM, nullable=False)

    trips: Mapped[list["Trip"]] = relationship("Trip", back_populates="car")
