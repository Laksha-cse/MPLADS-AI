"""
Executable Local Server Runner for Phase 4A Backend API
SIH26102 — Problem Statement SIH26102

Runs the Uvicorn ASGI server hosting the FastAPI decision-support application.
"""

import sys
import os
from pathlib import Path
import uvicorn

# Ensure project root is in Python sys.path
PROJECT_ROOT = Path(__file__).resolve().parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.api.config import settings

def main():
    print("=" * 80)
    print("  MPLADS AI MONITORING & DECISION-SUPPORT BACKEND API (PHASE 4A)")
    print(f"  Project ID:     {settings.PROJECT_ID}")
    print(f"  Phase:          {settings.PHASE}")
    print(f"  Version:        {settings.APP_VERSION}")
    print("=" * 80)
    print(f"  Base URL:       http://{settings.HOST}:{settings.PORT}")
    print(f"  API Docs (UI):  http://{settings.HOST}:{settings.PORT}/docs")
    print(f"  ReDoc View:     http://{settings.HOST}:{settings.PORT}/redoc")
    print(f"  Health Check:   http://{settings.HOST}:{settings.PORT}/api/health")
    print("=" * 80)
    print("Starting server... Press Ctrl+C to terminate.")
    
    uvicorn.run(
        "src.api.main:app",
        host=settings.HOST,
        port=settings.PORT,
        reload=False,
        log_level="info"
    )

if __name__ == "__main__":
    main()
