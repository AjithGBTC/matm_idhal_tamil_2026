import jwt
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import text

from app.api.v1.api import api_router
from app.core.config import settings
from app.core.security import decode_access_token
from app.core.database import engine
from app.core.seed import seed_database
from app.websockets import manager

app = FastAPI(title="Manam Matrimony SaaS API", version="0.1.0", description="Tenant-scoped administration API for the Manam matrimony platform.", docs_url="/docs", redoc_url="/redoc")

@app.on_event("startup")
def on_startup():
    try:
        seed_database()
    except Exception as e:
        print(f"Error during startup seeding: {e}")

cors_origins_list = list(settings.cors_origins)
has_wildcard = "*" in settings.cors_origins or "all" in settings.cors_origins

app.add_middleware(
    CORSMiddleware,
    allow_origins=[] if has_wildcard else cors_origins_list,
    allow_origin_regex=r"^https?://.*$" if has_wildcard else (r"^https?://(localhost|127\.0\.0\.1)(:\d+)?$" if settings.app_env == "development" else None),
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.include_router(api_router)


@app.get("/", tags=["health"])
def root():
    """Useful landing response when the API address is opened in a browser."""
    return {
        "service": "Manam Matrimony SaaS API",
        "status": "ok",
        "docs": "/docs",
        "health": "/health",
    }

@app.websocket("/ws/tenant/{tenant_id}")
async def tenant_events(websocket: WebSocket, tenant_id: int):
    token = websocket.query_params.get("token")
    try:
        claims = decode_access_token(token or "")
        if claims.get("tenant_id") != tenant_id or claims.get("role") == "super_admin":
            raise ValueError("tenant mismatch")
    except (jwt.PyJWTError, ValueError, RuntimeError):
        await websocket.close(code=1008, reason="Authentication required")
        return
    await manager.connect(tenant_id, websocket)
    try:
        while True:
            await websocket.receive_text()
    except WebSocketDisconnect:
        await manager.disconnect(tenant_id, websocket)


@app.get("/health", tags=["health"])
def health():
    try:
        with engine.connect() as connection:
            connection.execute(text("SELECT 1"))
    except Exception as exc:
        return {"status": "degraded", "service": "manam-api", "database": "unavailable", "detail": str(exc) if settings.app_env == "development" else None}
    return {"status": "ok", "service": "manam-api", "database": "ok"}
