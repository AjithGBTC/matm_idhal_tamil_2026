"""Single-platform administration endpoints used by the web control panel."""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.api.v1.endpoints.tenant import tenant_principal
from app.core.database import get_db
from app.models import AuditEvent, MemberProfile, ProfilePhoto

router = APIRouter()


def _profile(db: Session, scope_id: int, profile_id: int) -> MemberProfile:
    item = db.scalar(select(MemberProfile).where(MemberProfile.id == profile_id, MemberProfile.tenant_id == scope_id))
    if item is None:
        raise HTTPException(status_code=404, detail="Profile not found")
    return item


@router.get("/dashboard/stats")
def dashboard_stats(principal: dict = Depends(tenant_principal), db: Session = Depends(get_db)):
    scope_id = principal["tenant_id"]
    total = db.scalar(select(func.count(MemberProfile.id)).where(MemberProfile.tenant_id == scope_id)) or 0
    active = db.scalar(select(func.count(MemberProfile.id)).where(MemberProfile.tenant_id == scope_id, MemberProfile.is_active.is_(True))) or 0
    pending = db.scalar(select(func.count(MemberProfile.id)).where(MemberProfile.tenant_id == scope_id, MemberProfile.verification_status == "pending")) or 0
    photos = db.scalar(select(func.count(ProfilePhoto.id)).join(MemberProfile).where(MemberProfile.tenant_id == scope_id, ProfilePhoto.status == "pending")) or 0
    premium = db.scalar(select(func.count(MemberProfile.id)).where(MemberProfile.tenant_id == scope_id, MemberProfile.subscription_tier != "free")) or 0
    return {"success": True, "data": {"total_profiles": total, "active_profiles": active, "pending_profiles": pending, "pending_photos": photos, "paid_subscribers": premium}}


@router.get("/profiles/pending-approvals")
def pending_profiles(page: int = 1, page_size: int = 20, principal: dict = Depends(tenant_principal), db: Session = Depends(get_db)):
    page, page_size = max(page, 1), min(max(page_size, 1), 100)
    base = [MemberProfile.tenant_id == principal["tenant_id"], MemberProfile.verification_status == "pending"]
    total = db.scalar(select(func.count(MemberProfile.id)).where(*base)) or 0
    rows = db.scalars(select(MemberProfile).where(*base).order_by(MemberProfile.created_at).offset((page - 1) * page_size).limit(page_size)).all()
    return {"success": True, "data": [{"id": p.id, "full_name": p.full_name, "email": p.email, "mobile": p.mobile, "created_at": p.created_at} for p in rows], "meta": {"total": total, "page": page, "page_size": page_size}}


@router.patch("/profiles/{profile_id}/approve")
def approve_profile(profile_id: int, principal: dict = Depends(tenant_principal), db: Session = Depends(get_db)):
    profile = _profile(db, principal["tenant_id"], profile_id)
    profile.verification_status, profile.is_verified = "approved", True
    db.add(AuditEvent(actor_id=principal["id"], tenant_id=principal["tenant_id"], action="profile_approved", module="profiles", record_id=str(profile.id)))
    db.commit()
    return {"success": True, "message": "Profile approved", "data": {"id": profile.id, "verification_status": profile.verification_status}}


@router.patch("/profiles/{profile_id}/reject")
def reject_profile(profile_id: int, principal: dict = Depends(tenant_principal), db: Session = Depends(get_db)):
    profile = _profile(db, principal["tenant_id"], profile_id)
    profile.verification_status, profile.is_verified = "rejected", False
    db.add(AuditEvent(actor_id=principal["id"], tenant_id=principal["tenant_id"], action="profile_rejected", module="profiles", record_id=str(profile.id)))
    db.commit()
    return {"success": True, "message": "Profile rejected", "data": {"id": profile.id, "verification_status": profile.verification_status}}
