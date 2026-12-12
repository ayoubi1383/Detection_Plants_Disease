"""FastAPI application factory."""
from __future__ import annotations

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.routes import health, predict
from app.core.config import settings


def create_app() -> FastAPI:
    app = FastAPI(title=settings.app_name, version=settings.version)

    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    app.include_router(health.router, prefix=settings.api_prefix)
    app.include_router(predict.router, prefix=settings.api_prefix)

    @app.get("/")
    def root() -> dict:
        return {"app": settings.app_name, "version": settings.version,
                "docs": "/docs", "health": f"{settings.api_prefix}/health",
                "predict": f"{settings.api_prefix}/predict"}

    return app


app = create_app()
