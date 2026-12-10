from aiogram import F, Router

from config import settings

router = Router(name="admin")
router.message.filter(F.from_user.id.in_(settings.admin_ids))
router.callback_query.filter(F.from_user.id.in_(settings.admin_ids))

from handlers.admin import cars_menu, main_menu, orders_menu, routes_menu  # noqa: E402,F401

__all__ = ["router"]
