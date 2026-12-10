from handlers.admin import router as admin_router
from handlers.client import router as client_router
from handlers.common import router as common_router

__all__ = ["admin_router", "client_router", "common_router"]
