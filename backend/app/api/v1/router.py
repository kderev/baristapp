"""Root API v1 router aggregating all BaristApp endpoints."""

from fastapi import APIRouter

from app.api.v1 import (
    ai,
    auth,
    coffees,
    dashboard,
    dial_in,
    equipment,
    extractions,
    health,
    profile,
    uploads,
)

api_router = APIRouter(prefix="/api/v1")
api_router.include_router(health.router)
api_router.include_router(auth.router)
api_router.include_router(profile.router)
api_router.include_router(equipment.router)
api_router.include_router(coffees.router)
api_router.include_router(extractions.router)
api_router.include_router(dial_in.router)
api_router.include_router(ai.router)
api_router.include_router(uploads.router)
api_router.include_router(dashboard.router)
