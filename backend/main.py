"""
SurakshaNet — FastAPI Application Entrypoint
Mounts all routes, configures CORS, and sets up error handling.
Ref: Phase 5 Steps 5.1–5.8
"""

import sys
import os

# Add parent directory to path for absolute imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import logging
from contextlib import asynccontextmanager
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles

from backend.config import settings
from backend.utils.logging import setup_logging
from backend.routes import analyze, status, report, health
from backend.schemas.errors import ValidationError, UpstreamServiceError, RateLimitError, NotFoundError


# ============================================================
# LIFESPAN (startup/shutdown)
# ============================================================
@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application startup and shutdown hooks."""
    setup_logging(settings.LOG_LEVEL)
    logger = logging.getLogger(__name__)
    logger.info(f"SurakshaNet starting in {settings.APP_ENV} mode")
    yield
    logger.info("SurakshaNet shutting down")


# ============================================================
# APP CREATION
# ============================================================
app = FastAPI(
    title="SurakshaNet API",
    description="AI-Powered Trust & Safety — Scam Detection & Deepfake Shield",
    version="1.0.0",
    lifespan=lifespan,
    docs_url="/docs",
    redoc_url="/redoc",
)


# ============================================================
# CORS MIDDLEWARE
# ============================================================
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Permissive for hackathon; lock down for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ============================================================
# ERROR HANDLERS
# ============================================================
@app.exception_handler(ValidationError)
async def validation_error_handler(request: Request, exc: ValidationError):
    return JSONResponse(
        status_code=400,
        content={"error": "validation_error", "message": exc.message}
    )


@app.exception_handler(RateLimitError)
async def rate_limit_handler(request: Request, exc: RateLimitError):
    return JSONResponse(
        status_code=429,
        content={"error": "rate_limit_exceeded", "message": exc.message}
    )


@app.exception_handler(NotFoundError)
async def not_found_handler(request: Request, exc: NotFoundError):
    return JSONResponse(
        status_code=404,
        content={"error": "not_found", "message": exc.message}
    )


@app.exception_handler(UpstreamServiceError)
async def upstream_error_handler(request: Request, exc: UpstreamServiceError):
    return JSONResponse(
        status_code=503,
        content={
            "error": "service_unavailable",
            "message": "An upstream AI service is temporarily unavailable. Please try again."
        }
    )


@app.exception_handler(Exception)
async def generic_error_handler(request: Request, exc: Exception):
    logger = logging.getLogger(__name__)
    logger.error(f"Unhandled error: {type(exc).__name__}: {str(exc)}")
    return JSONResponse(
        status_code=500,
        content={
            "error": "internal_error",
            "message": "An unexpected error occurred. Please try again."
        }
    )


# ============================================================
# ROUTE MOUNTING
# ============================================================
app.include_router(analyze.router)
app.include_router(status.router)
app.include_router(report.router)
app.include_router(health.router)

# Mount frontend static files
frontend_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "frontend")
if os.path.exists(frontend_path):
    app.mount("/", StaticFiles(directory=frontend_path, html=True), name="frontend")


# ============================================================
# RUN (for local development)
# ============================================================
if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host=settings.APP_HOST,
        port=settings.APP_PORT,
        reload=True,
        log_level=settings.LOG_LEVEL.lower()
    )
