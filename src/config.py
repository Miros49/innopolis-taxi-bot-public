from __future__ import annotations

import json
import re
from enum import IntEnum, StrEnum

from pydantic import AliasChoices, Field, SecretStr, computed_field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    token: str = Field(..., validation_alias="TOKEN")
    admin_ids_raw: str = Field(..., validation_alias=AliasChoices("ADMIN_ID", "ADMIN_IDS"))
    database_dsn: str = Field(..., validation_alias="DATABASE_DSN")
    redis_dsn: str = Field("redis://localhost:6379/0", validation_alias="REDIS_DSN")
    log_level: str = Field("INFO", validation_alias="LOG_LEVEL")
    telegram_proxy_url: SecretStr | None = Field(None, validation_alias="TELEGRAM_PROXY_URL")

    @field_validator("telegram_proxy_url", mode="before")
    @classmethod
    def normalize_telegram_proxy_url(cls, value):
        if isinstance(value, str):
            return value.strip() or None
        return value

    @computed_field
    def admin_ids(self) -> list[int]:
        value = self.admin_ids_raw

        if isinstance(value, int):
            return [value]

        if isinstance(value, (list, tuple, set)):
            return [int(v) for v in value]

        if isinstance(value, str):
            value = value.strip()
            if not value:
                raise ValueError("ADMIN_ID is empty")

            # Allow JSON list or a simple comma/space separated string.
            try:
                parsed = json.loads(value)
            except json.JSONDecodeError:
                parsed = value

            if isinstance(parsed, (list, tuple, set)):
                parts = parsed
            elif isinstance(parsed, int):
                parts = [parsed]
            elif isinstance(parsed, str):
                parts = [p for p in re.split(r"[\s,]+", parsed.strip()) if p]
            else:
                raise ValueError("Unsupported ADMIN_ID format")

            if not parts:
                raise ValueError("ADMIN_ID is empty")

            return [int(p) for p in parts]

        raise ValueError("Unsupported ADMIN_ID format")


settings = Settings()


point_name_max_len = 350
date_max_len = 100
additional_info_max_len = 1000
car_info_max_len = 50


class TripState(IntEnum):
    WAIT_FOR_CAR_ASSIGN = 1
    CAR_ASSIGNED = 2
    NO_CARS = 3


class ResponseType(IntEnum):
    ACCEPT = 1
    DENY = 2


class RouteState(IntEnum):
    ACTIVE = 1
    DELETED = 0


class CarState(IntEnum):
    ACTIVE = 1
    DELETED = 0


class TaxiClass(StrEnum):
    ECONOM = "econom"
    COMFORT = "comfort"


TAXI_CLASS_MULTIPLIERS: dict[TaxiClass, float] = {
    TaxiClass.ECONOM: 1.0,
    TaxiClass.COMFORT: 1.25,
}


def resolve_taxi_class(value: str | TaxiClass | None) -> TaxiClass:
    if isinstance(value, TaxiClass):
        return value

    if isinstance(value, str):
        try:
            return TaxiClass(value)
        except ValueError:
            return TaxiClass.ECONOM

    return TaxiClass.ECONOM


class Languages(IntEnum):
    RUS = 0
    ENG = 1
    TAT = 2
    CHINESE = 3
