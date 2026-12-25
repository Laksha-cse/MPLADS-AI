"""
API Routes Package Export Interface
SIH26102 — Problem Statement SIH26102
"""

from .health import router as health_router
from .works import router as works_router
from .alerts import router as alerts_router
from .priority import router as priority_router
from .summaries import router as summaries_router
from .search import router as search_router

__all__ = [
    "health_router",
    "works_router",
    "alerts_router",
    "priority_router",
    "summaries_router",
    "search_router"
]
