from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import String, func, or_, select
from sqlalchemy.orm import Session

from app.api.v1.endpoints.tenant import tenant_principal
from app.core.database import get_db
from app.models import AuditEvent, MemberProfile, ProfileInteraction, ProfilePhoto
from app.schemas.matrimony import InteractionCreate, InteractionDecision, PhotoCreate, PhotoReview, ProfileCreate, ProfileOut, ProfileUpdate
from app.websockets import manager

router = APIRouter()


def _profile(db: Session, tenant_id: int, profile_id: int) -> MemberProfile:
    profile = db.scalar(select(MemberProfile).where(MemberProfile.id == profile_id, MemberProfile.tenant_id == tenant_id))
    if not profile:
        raise HTTPException(status_code=404, detail="Profile not found")
    return profile


@router.get("")
def list_profiles(q: str | None = None, status: str | None = None, page: int = 1, page_size: int = 20, principal: dict = Depends(tenant_principal), db: Session = Depends(get_db)):
    page = max(1, page); page_size = min(max(1, page_size), 100)
    filters = [MemberProfile.tenant_id == principal["tenant_id"]]
    if q:
        term = f"%{q.strip()}%"
        filters.append(or_(MemberProfile.full_name.ilike(term), MemberProfile.email.ilike(term), MemberProfile.mobile.ilike(term), func.cast(MemberProfile.id, String).ilike(term)))
    if status:
        filters.append(MemberProfile.verification_status == status)
    total = db.scalar(select(func.count(MemberProfile.id)).where(*filters)) or 0
    rows = db.scalars(select(MemberProfile).where(*filters).order_by(MemberProfile.created_at.desc()).offset((page - 1) * page_size).limit(page_size)).all()
    return {"items": [{"id": item.id, "full_name": item.full_name, "email": item.email, "mobile": item.mobile, "age": item.age, "city": item.city, "religion": item.religion, "profession": item.profession, "verification_status": item.verification_status, "is_verified": item.is_verified, "is_active": item.is_active, "subscription_tier": item.subscription_tier, "created_at": item.created_at} for item in rows], "total": total, "page": page, "page_size": page_size}


@router.post("/{profile_id}/verification/{decision}")
async def review_profile(profile_id: int, decision: str, principal: dict = Depends(tenant_principal), db: Session = Depends(get_db)):
    if decision not in {"approve", "reject", "flag"}:
        raise HTTPException(status_code=422, detail="Decision must be approve, reject, or flag")
    profile = _profile(db, principal["tenant_id"], profile_id)
    profile.verification_status = {"approve": "approved", "reject": "rejected", "flag": "flagged"}[decision]
    profile.is_verified = decision == "approve"
    action = {"approve": "profile_approved", "reject": "profile_rejected", "flag": "profile_flagged"}[decision]
    db.add(AuditEvent(actor_id=principal["id"], tenant_id=principal["tenant_id"], action=action, module="verification", record_id=str(profile_id)))
    db.commit(); db.refresh(profile)
    await manager.publish(principal["tenant_id"], "profile.verification_reviewed", {"profile_id": profile_id, "status": profile.verification_status})
    return {"id": profile.id, "verification_status": profile.verification_status, "is_verified": profile.is_verified}


@router.post("", response_model=ProfileOut, status_code=status.HTTP_201_CREATED, responses={403: {"description": "Insufficient permission"}})
async def create_profile(body: ProfileCreate, principal: dict = Depends(tenant_principal), db: Session = Depends(get_db)):
    profile = MemberProfile(tenant_id=principal["tenant_id"], **body.model_dump())
    db.add(profile); db.commit(); db.refresh(profile)
    await manager.publish(principal["tenant_id"], "profile.created", {"profile_id": profile.id})
    return profile


@router.get("/{profile_id}", response_model=ProfileOut, responses={404: {"description": "Profile not found"}})
def get_profile(profile_id: int, principal: dict = Depends(tenant_principal), db: Session = Depends(get_db)):
    return _profile(db, principal["tenant_id"], profile_id)


@router.patch("/{profile_id}", response_model=ProfileOut)
async def update_profile(profile_id: int, body: ProfileUpdate, principal: dict = Depends(tenant_principal), db: Session = Depends(get_db)):
    profile = _profile(db, principal["tenant_id"], profile_id)
    for name, value in body.model_dump(exclude_unset=True).items(): setattr(profile, name, value)
    db.commit(); db.refresh(profile)
    await manager.publish(principal["tenant_id"], "profile.updated", {"profile_id": profile.id})
    return profile


@router.post("/{profile_id}/photos", status_code=201)
def upload_photo(profile_id: int, body: PhotoCreate, principal: dict = Depends(tenant_principal), db: Session = Depends(get_db)):
    _profile(db, principal["tenant_id"], profile_id)
    photo = ProfilePhoto(profile_id=profile_id, storage_key=body.storage_key)
    db.add(photo); db.commit(); db.refresh(photo)
    return {"id": photo.id, "status": photo.status}


@router.post("/{profile_id}/photos/{photo_id}/approve")
async def approve_photo(profile_id: int, photo_id: int, principal: dict = Depends(tenant_principal), db: Session = Depends(get_db)):
    _profile(db, principal["tenant_id"], profile_id)
    photo = db.scalar(select(ProfilePhoto).where(ProfilePhoto.id == photo_id, ProfilePhoto.profile_id == profile_id))
    if not photo: raise HTTPException(status_code=404, detail="Photo not found")
    photo.status, photo.reviewed_by = "approved", principal["id"]; db.commit()
    await manager.publish(principal["tenant_id"], "photo.reviewed", {"profile_id": profile_id, "photo_id": photo_id, "status": "approved"})
    return {"id": photo.id, "status": photo.status}


@router.post("/{profile_id}/photos/{photo_id}/reject")
async def reject_photo(profile_id: int, photo_id: int, body: PhotoReview, principal: dict = Depends(tenant_principal), db: Session = Depends(get_db)):
    _profile(db, principal["tenant_id"], profile_id)
    photo = db.scalar(select(ProfilePhoto).where(ProfilePhoto.id == photo_id, ProfilePhoto.profile_id == profile_id))
    if not photo: raise HTTPException(status_code=404, detail="Photo not found")
    photo.status, photo.rejection_reason, photo.reviewed_by = "rejected", body.reason, principal["id"]; db.commit()
    return {"id": photo.id, "status": photo.status}


@router.post("/{profile_id}/interactions", status_code=201)
def create_interaction(profile_id: int, body: InteractionCreate, principal: dict = Depends(tenant_principal), db: Session = Depends(get_db)):
    tenant_id = principal["tenant_id"]; _profile(db, tenant_id, profile_id); _profile(db, tenant_id, body.to_profile_id)
    if profile_id == body.to_profile_id: raise HTTPException(status_code=422, detail="A profile cannot interact with itself")
    interaction = db.scalar(select(ProfileInteraction).where(ProfileInteraction.tenant_id == tenant_id, ProfileInteraction.from_profile_id == profile_id, ProfileInteraction.to_profile_id == body.to_profile_id))
    if interaction: interaction.kind, interaction.status = body.kind, "sent"
    else: interaction = ProfileInteraction(tenant_id=tenant_id, from_profile_id=profile_id, to_profile_id=body.to_profile_id, kind=body.kind); db.add(interaction)
    db.commit(); db.refresh(interaction)
    return {"id": interaction.id, "kind": interaction.kind, "status": interaction.status}


@router.patch("/interactions/{interaction_id}")
def decide_interaction(interaction_id: int, body: InteractionDecision, principal: dict = Depends(tenant_principal), db: Session = Depends(get_db)):
    interaction = db.scalar(select(ProfileInteraction).where(ProfileInteraction.id == interaction_id, ProfileInteraction.tenant_id == principal["tenant_id"]))
    if not interaction: raise HTTPException(status_code=404, detail="Interaction not found")
    interaction.status = body.status; db.commit()
    return {"id": interaction.id, "status": interaction.status}
