"""
Dependency Injection Providers for Phase 4A API
SIH26102 — Problem Statement SIH26102
"""

import logging
from typing import Optional

from .repositories.work_repository import WorkRepository
from .repositories.alert_repository import AlertRepository
from .repositories.summary_repository import SummaryRepository

from .services.work_service import WorkService
from .services.alert_service import AlertService
from .services.priority_service import PriorityService
from .services.summary_service import SummaryService
from .services.search_service import SearchService

logger = logging.getLogger("Dependencies")

# Singleton Instances
_work_repo: Optional[WorkRepository] = None
_alert_repo: Optional[AlertRepository] = None
_summary_repo: Optional[SummaryRepository] = None

_work_service: Optional[WorkService] = None
_alert_service: Optional[AlertService] = None
_priority_service: Optional[PriorityService] = None
_summary_service: Optional[SummaryService] = None
_search_service: Optional[SearchService] = None


def init_repositories() -> None:
    """Initializes and loads all analytical repositories into memory."""
    global _work_repo, _alert_repo, _summary_repo
    global _work_service, _alert_service, _priority_service, _summary_service, _search_service
    
    logger.info("Initializing application repositories and services...")
    
    _work_repo = WorkRepository()
    _work_repo.load_data()
    
    _alert_repo = AlertRepository()
    _alert_repo.load_data()
    
    _summary_repo = SummaryRepository()
    _summary_repo.load_data()
    
    _work_service = WorkService(_work_repo, _alert_repo)
    _alert_service = AlertService(_alert_repo, _work_repo)
    _priority_service = PriorityService(_alert_repo)
    _summary_service = SummaryService(_summary_repo, _work_repo, _alert_repo)
    _search_service = SearchService(_work_repo, _alert_repo)
    
    logger.info("All repositories and services successfully initialized.")


def get_work_repository() -> WorkRepository:
    global _work_repo
    if _work_repo is None:
        init_repositories()
    return _work_repo


def get_alert_repository() -> AlertRepository:
    global _alert_repo
    if _alert_repo is None:
        init_repositories()
    return _alert_repo


def get_summary_repository() -> SummaryRepository:
    global _summary_repo
    if _summary_repo is None:
        init_repositories()
    return _summary_repo


def get_work_service() -> WorkService:
    global _work_service
    if _work_service is None:
        init_repositories()
    return _work_service


def get_alert_service() -> AlertService:
    global _alert_service
    if _alert_service is None:
        init_repositories()
    return _alert_service


def get_priority_service() -> PriorityService:
    global _priority_service
    if _priority_service is None:
        init_repositories()
    return _priority_service


def get_summary_service() -> SummaryService:
    global _summary_service
    if _summary_service is None:
        init_repositories()
    return _summary_service


def get_search_service() -> SearchService:
    global _search_service
    if _search_service is None:
        init_repositories()
    return _search_service
