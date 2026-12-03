from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, Field
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.v1.endpoints.tenant import tenant_principal
from app.core.database import get_db
from app.models import AppConfiguration, AuditEvent
from app.websockets import manager

router = APIRouter()

DEFAULT_FEATURES = {
    "subscription_required": True,
    "astrologers": False,
    "agents": False,
    "events": False,
    "chat": True,
    "horoscope": True,
    "profile_verification": True,
    "photo_uploads": True,
    "interests": True,
    "profile_search": True,
}


class ConfigurationUpdate(BaseModel):
    value: dict = Field(default_factory=dict)


def _serialize(item: AppConfiguration) -> dict:
    return {"key": item.key, "value": item.value, "version": item.version, "updated_at": item.updated_at}


@router.get("")
def get_configuration(principal: dict = Depends(tenant_principal), db: Session = Depends(get_db)):
    rows = db.scalars(select(AppConfiguration).where(AppConfiguration.tenant_id == principal["tenant_id"]).order_by(AppConfiguration.key)).all()
    values = {row.key: _serialize(row) for row in rows}
    if "features" not in values:
        values["features"] = {"key": "features", "value": DEFAULT_FEATURES, "version": 0, "updated_at": None}
    return {"items": values, "generated_at": datetime.now(timezone.utc)}


@router.get("/public")
def get_public_configuration(tenant_id: int = 1, db: Session = Depends(get_db)):
    """Safe mobile bootstrap endpoint; intentionally exposes only non-sensitive app settings."""
    rows = db.scalars(select(AppConfiguration).where(AppConfiguration.tenant_id == tenant_id, AppConfiguration.key.in_(["features", "maintenance", "app_version", "limits"]))).all()
    data = {row.key: row.value for row in rows}
    data.setdefault("features", DEFAULT_FEATURES)
    return {"data": data}


@router.put("/{key}")
async def update_configuration(key: str, body: ConfigurationUpdate, principal: dict = Depends(tenant_principal), db: Session = Depends(get_db)):
    if key not in {"features", "maintenance", "app_version", "limits"}:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail="Unsupported configuration key")
    if key == "features" and not set(body.value).issubset(DEFAULT_FEATURES):
        raise HTTPException(status_code=422, detail="Unknown feature toggle")
    row = db.scalar(select(AppConfiguration).where(AppConfiguration.tenant_id == principal["tenant_id"], AppConfiguration.key == key))
    old_value = row.value if row else {}
    if row is None:
        row = AppConfiguration(tenant_id=principal["tenant_id"], key=key, value=body.value, updated_by=principal["id"])
        db.add(row)
    else:
        row.value, row.version, row.updated_by = body.value, row.version + 1, principal["id"]
    db.add(AuditEvent(actor_id=principal["id"], tenant_id=principal["tenant_id"], action="app_configuration_updated", module="app_configuration", record_id=key, details={"previous": old_value, "current": body.value}))
    db.commit(); db.refresh(row)
    await manager.publish(principal["tenant_id"], "app.configuration_updated", {"key": key, "version": row.version})
    return _serialize(row)
