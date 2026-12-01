"""Root API v1 router aggregating all BaristApp endpoints."""

from fastapi import APIRouter

from app.api.v1 import (
    academy,
    ai,
    auth,
    backups,
    budget,
    coffees,
    dashboard,
    data_portability,
    dial_in,
    discovery,
    equipment,
    extractions,
    health,
    integrations,
    maintenance,
    passkeys,
    passport,
    profile,
    recipes,
    stats,
    uploads,
)

api_router = APIRouter(prefix="/api/v1")
api_router.include_router(health.router)
api_router.include_router(auth.router)
api_router.include_router(passkeys.router)
api_router.include_router(backups.router)
api_router.include_router(profile.router)
api_router.include_router(equipment.router)
api_router.include_router(coffees.router)
api_router.include_router(extractions.router)
api_router.include_router(dial_in.router)
api_router.include_router(ai.router)
api_router.include_router(stats.router)
api_router.include_router(recipes.router)
api_router.include_router(maintenance.router)
api_router.include_router(academy.router)
api_router.include_router(budget.router)
api_router.include_router(passport.router)
api_router.include_router(discovery.router)
api_router.include_router(data_portability.router)
api_router.include_router(integrations.router)
api_router.include_router(uploads.router)
api_router.include_router(dashboard.router)
