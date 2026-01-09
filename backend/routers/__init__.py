"""API routers for Doc2Deal."""
from .documents import router as documents_router
from .deals import router as deals_router

__all__ = ["documents_router", "deals_router"]
