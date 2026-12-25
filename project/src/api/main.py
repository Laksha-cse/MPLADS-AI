"""
FastAPI Application Entry Point for Phase 4A Backend API
SIH26102 — Problem Statement SIH26102

MPLADS AI Monitoring Decision-Support API
"""

import logging
from contextlib import asynccontextmanager
from fastapi import FastAPI, Request, status
from fastapi.responses import JSONResponse, RedirectResponse
from fastapi.middleware.cors import CORSMiddleware
from fastapi.exceptions import RequestValidationError
from starlette.exceptions import HTTPException as StarletteHTTPException

from .config import settings
from .dependencies import init_repositories
from .routes.health import router as health_router
from .routes.works import router as works_router
from .routes.alerts import router as alerts_router
from .routes.priority import router as priority_router
from .routes.summaries import router as summaries_router
from .routes.search import router as search_router
from .routes.project_analysis import router as project_analysis_router

# Configure Logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s"
)
logger = logging.getLogger("MPLADS_API")


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Lifespan event to load in-memory analytical datasets on startup."""
    logger.info("Application starting up... Loading analytical datasets into memory.")
    init_repositories()
    logger.info("Application startup complete. Ready to serve requests.")
    yield
    logger.info("Application shutting down...")


# Initialize FastAPI Application
app = FastAPI(
    title=settings.APP_TITLE,
    description=settings.APP_DESCRIPTION,
    version=settings.APP_VERSION,
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json",
    lifespan=lifespan
)

# CORS Middleware (Enable for prospective frontend integration)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount Modular Routers under /api
app.include_router(health_router, prefix="/api")
app.include_router(works_router, prefix="/api")
app.include_router(alerts_router, prefix="/api")
app.include_router(priority_router, prefix="/api")
app.include_router(summaries_router, prefix="/api")
app.include_router(search_router, prefix="/api")
app.include_router(project_analysis_router, prefix="/api")


# Root Route
@app.get("/", include_in_schema=False)
def root_redirect():
    """Redirects root URL to interactive Swagger documentation."""
    return RedirectResponse(url="/docs")


# -------------------------------------------------------------
# Clean JSON Exception Handlers
# -------------------------------------------------------------
@app.exception_handler(StarletteHTTPException)
async def http_exception_handler(request: Request, exc: StarletteHTTPException):
    """Custom HTTP exception handler producing standardized JSON envelopes."""
    if isinstance(exc.detail, dict) and "error" in exc.detail:
        payload = exc.detail
    else:
        error_code = "RESOURCE_NOT_FOUND" if exc.status_code == 404 else f"HTTP_{exc.status_code}"
        payload = {
            "error": error_code,
            "message": str(exc.detail)
        }
    return JSONResponse(status_code=exc.status_code, content=payload)


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    """Handles query/path validation errors without exposing internal tracebacks."""
    validation_errors = exc.errors()
    first_error = validation_errors[0] if validation_errors else {}
    msg = first_error.get("msg", "Invalid request parameters.")
    loc = " -> ".join([str(l) for l in first_error.get("loc", [])])
    # Strip non-JSON context objects (e.g. ValueError instances from Pydantic).
    safe_details = [
        {"loc": error.get("loc", []), "msg": error.get("msg", "Invalid value."), "type": error.get("type", "value_error")}
        for error in validation_errors
    ]
    return JSONResponse(
        status_code=status.HTTP_400_BAD_REQUEST,
        content={
            "error": "INVALID_PARAMETER",
            "message": f"Validation error at '{loc}': {msg}",
            "details": safe_details
        }
    )


@app.exception_handler(Exception)
async def generic_exception_handler(request: Request, exc: Exception):
    """Prevents unhandled Python exceptions from leaking raw tracebacks to clients."""
    logger.exception(f"Unhandled exception while processing {request.method} {request.url.path}: {exc}")
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={
            "error": "INTERNAL_SERVER_ERROR",
            "message": "An unexpected server error occurred. Please contact the system administrator."
        }
    )


