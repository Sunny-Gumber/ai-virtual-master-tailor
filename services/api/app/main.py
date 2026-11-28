# SPDX-License-Identifier: AGPL-3.0-or-later
"""FastAPI entrypoint for NAVIC — AI Virtual Master Tailor backend (Phase 2)."""

from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.routes import admin, auth, custom_fields, customers, measurements, studio
from app.core.config import get_settings

settings = get_settings()


@asynccontextmanager
async def lifespan(_app: FastAPI) -> AsyncGenerator[None, None]:
    get_settings().validate_runtime_security()
    yield


app = FastAPI(
    title=settings.app_name,
    version="0.3.0",
    lifespan=lifespan,
    description=(
        "Open-source backend for NAVIC (AI Virtual Master Tailor). "
        "Delivers Auth, RBAC, Customer Isolation, Measurement Studio, Parametric Pattern "
        "Drafting, Geometry-Driven Fabric & Cutting Layouts, Execution Guides, and 1:1 PDFs."
    ),
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health", tags=["System"])
@app.get("/api/v1/health", tags=["System"])
def health_check() -> dict[str, str]:
    return {"status": "ok", "version": "0.3.0", "phase": "3"}


API_PREFIX = "/api/v1"
app.include_router(auth.router, prefix=API_PREFIX)
app.include_router(customers.router, prefix=API_PREFIX)
app.include_router(measurements.router, prefix=API_PREFIX)
app.include_router(custom_fields.router, prefix=API_PREFIX)
app.include_router(admin.router, prefix=API_PREFIX)
app.include_router(studio.router, prefix=API_PREFIX)
