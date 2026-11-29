from fastapi import APIRouter

from app.api.v1.endpoints import admin, app_config, auth, control, matches, platform, profiles, tenant

api_router = APIRouter(prefix="/api/v1")
api_router.include_router(auth.router, prefix="/auth", tags=["authentication"])
api_router.include_router(platform.router, prefix="/super-admin", tags=["super admin"])
api_router.include_router(tenant.router, prefix="/tenant", tags=["tenant administration"])
api_router.include_router(profiles.router, prefix="/profiles", tags=["member profiles"])
api_router.include_router(matches.router, prefix="/matches", tags=["matchmaking"])
api_router.include_router(control.router, prefix="/control", tags=["remote control"])
api_router.include_router(app_config.router, prefix="/app-config", tags=["mobile app configuration"])
api_router.include_router(admin.router, prefix="/admin", tags=["admin control panel"])
