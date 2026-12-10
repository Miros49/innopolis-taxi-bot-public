from aiogram import Router

router = Router(name="client")

from handlers.client import create_trip, main_menu, registration, settings_menu  # noqa: E402,F401

__all__ = ["router"]
