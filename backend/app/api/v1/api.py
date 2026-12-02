from fastapi import APIRouter

from app.api.v1.endpoints import (
    admin,
    app_config,
    astrologers,
    auth,
    control,
    events,
    master_data,
    matches,
    platform,
    profile_purchases,
    profiles,
    subscription_plans,
    tenant,
)

api_router = APIRouter(prefix="/api/v1")
api_router.include_router(auth.router, prefix="/auth", tags=["authentication"])
api_router.include_router(platform.router, prefix="/super-admin", tags=["super admin"])
api_router.include_router(tenant.router, prefix="/tenant", tags=["tenant administration"])
api_router.include_router(profiles.router, prefix="/profiles", tags=["member profiles"])
api_router.include_router(matches.router, prefix="/matches", tags=["matchmaking"])
api_router.include_router(control.router, prefix="/control", tags=["remote control"])
api_router.include_router(app_config.router, prefix="/app-config", tags=["mobile app configuration"])
api_router.include_router(admin.router, prefix="/admin", tags=["admin control panel"])
api_router.include_router(master_data.router, prefix="/master-data", tags=["master data dropdowns"])
api_router.include_router(subscription_plans.router, prefix="/subscription-plans", tags=["subscription plans"])
api_router.include_router(profile_purchases.router, prefix="/profile-purchases", tags=["single profile unlocks"])
api_router.include_router(events.router, prefix="/events", tags=["matrimony events"])
api_router.include_router(astrologers.router, prefix="/astrologers", tags=["astrologers"])
