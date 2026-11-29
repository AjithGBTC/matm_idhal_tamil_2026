from datetime import datetime, timedelta, timezone
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.v1.endpoints.tenant import tenant_principal
from app.core.database import get_db
from app.models import MemberProfile, MobileCommand
from app.schemas.matrimony import PushNotification, SubscriptionGrant
from app.websockets import manager

router = APIRouter()

def _member(db: Session, tenant_id: int, profile_id: int) -> MemberProfile:
    member = db.scalar(select(MemberProfile).where(MemberProfile.id == profile_id, MemberProfile.tenant_id == tenant_id))
    if not member: raise HTTPException(status_code=404, detail="Profile not found")
    return member

@router.post("/push-notifications", status_code=202, responses={422: {"description": "Mass notification requires confirmation in the control agent"}})
async def send_push(body: PushNotification, principal: dict = Depends(tenant_principal), db: Session = Depends(get_db)):
    tenant_id = principal["tenant_id"]
    valid = list(db.scalars(select(MemberProfile.id).where(MemberProfile.tenant_id == tenant_id, MemberProfile.id.in_(body.target_profile_ids))))
    if len(valid) != len(set(body.target_profile_ids)): raise HTTPException(status_code=404, detail="One or more target profiles were not found")
    if len(valid) > 100 and not body.confirmed:
        raise HTTPException(status_code=422, detail="Confirmation is required before sending to more than 100 profiles")
    command = MobileCommand(tenant_id=tenant_id, command="push_notification", payload=body.model_dump(), created_by=principal["id"])
    db.add(command); db.commit(); db.refresh(command)
    await manager.publish(tenant_id, "control.push_queued", {"command_id": command.id, "recipients": len(valid)})
    return {"command_id": command.id, "status": command.status, "recipient_count": len(valid)}

@router.post("/profiles/{profile_id}/block")
async def block_profile(profile_id: int, principal: dict = Depends(tenant_principal), db: Session = Depends(get_db)):
    member = _member(db, principal["tenant_id"], profile_id); member.is_active = False; member.force_logout_at = datetime.now(timezone.utc)
    db.add(MobileCommand(tenant_id=principal["tenant_id"], target_profile_id=profile_id, command="force_logout", created_by=principal["id"]))
    db.commit(); await manager.publish(principal["tenant_id"], "profile.blocked", {"profile_id": profile_id})
    return {"profile_id": profile_id, "is_active": False}

@router.post("/profiles/{profile_id}/force-logout", status_code=202)
def force_logout(profile_id: int, principal: dict = Depends(tenant_principal), db: Session = Depends(get_db)):
    member = _member(db, principal["tenant_id"], profile_id); member.force_logout_at = datetime.now(timezone.utc)
    command = MobileCommand(tenant_id=principal["tenant_id"], target_profile_id=profile_id, command="force_logout", created_by=principal["id"]); db.add(command); db.commit(); db.refresh(command)
    return {"command_id": command.id, "status": command.status}

@router.post("/profiles/{profile_id}/subscription")
def grant_subscription(profile_id: int, body: SubscriptionGrant, principal: dict = Depends(tenant_principal), db: Session = Depends(get_db)):
    member = _member(db, principal["tenant_id"], profile_id); member.subscription_tier, member.contact_views_remaining = body.plan_type, body.contact_views
    db.add(MobileCommand(tenant_id=principal["tenant_id"], target_profile_id=profile_id, command="subscription_changed", payload={**body.model_dump(), "expires_at": (datetime.now(timezone.utc) + timedelta(days=body.duration_days)).isoformat()}, created_by=principal["id"]))
    db.commit()
    return {"profile_id": member.id, "plan_type": member.subscription_tier, "contact_views_remaining": member.contact_views_remaining}

@router.post("/profiles/{profile_id}/recalculate-matches", status_code=202)
def recalculate_matches(profile_id: int, principal: dict = Depends(tenant_principal), db: Session = Depends(get_db)):
    _member(db, principal["tenant_id"], profile_id)
    command = MobileCommand(tenant_id=principal["tenant_id"], target_profile_id=profile_id, command="recalculate_matches", created_by=principal["id"]); db.add(command); db.commit(); db.refresh(command)
    return {"command_id": command.id, "status": command.status}
