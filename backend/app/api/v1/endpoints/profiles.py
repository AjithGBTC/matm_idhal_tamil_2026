import uuid
from fastapi import APIRouter, Depends, File, HTTPException, UploadFile, status
from sqlalchemy import String, func, or_, select
from sqlalchemy.orm import Session

from app.api.v1.endpoints.tenant import tenant_principal
from app.core.database import get_db
from app.core.s3 import generate_presigned_upload_url, get_s3_public_url, is_s3_configured, upload_file_bytes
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
def list_profiles(
    q: str | None = None,
    gender: str | None = None,
    status: str | None = None,
    religion: str | None = None,
    caste: str | None = None,
    district: str | None = None,
    education: str | None = None,
    profession: str | None = None,
    marital_status: str | None = None,
    annual_income: str | None = None,
    rasi: str | None = None,
    nakshatra: str | None = None,
    subscription_tier: str | None = None,
    age_min: int | None = None,
    age_max: int | None = None,
    is_verified: bool | None = None,
    is_premium: bool | None = None,
    page: int = 1,
    page_size: int = 20,
    principal: dict = Depends(tenant_principal),
    db: Session = Depends(get_db),
):
    page = max(1, page)
    page_size = min(max(1, page_size), 100)
    filters = [MemberProfile.tenant_id == principal["tenant_id"]]

    if q:
        term = f"%{q.strip()}%"
        filters.append(
            or_(
                MemberProfile.full_name.ilike(term),
                MemberProfile.email.ilike(term),
                MemberProfile.mobile.ilike(term),
                MemberProfile.matrimony_id.ilike(term),
                func.cast(MemberProfile.id, String).ilike(term),
            )
        )

    if gender and gender.lower() != "all":
        val = "Bride" if "bride" in gender.lower() or "female" in gender.lower() else "Groom" if "groom" in gender.lower() or "male" in gender.lower() else gender
        filters.append(MemberProfile.gender.ilike(f"%{val}%"))

    if status and status.lower() != "all":
        filters.append(MemberProfile.verification_status == status)

    if religion and religion.lower() != "all":
        filters.append(MemberProfile.religion.ilike(f"%{religion.strip()}%"))

    if caste and caste.lower() != "all":
        filters.append(or_(MemberProfile.caste.ilike(f"%{caste.strip()}%"), MemberProfile.community.ilike(f"%{caste.strip()}%")))

    if district and district.lower() != "all":
        filters.append(or_(MemberProfile.district.ilike(f"%{district.strip()}%"), MemberProfile.native_district.ilike(f"%{district.strip()}%")))

    if education and education.lower() != "all":
        filters.append(MemberProfile.education.ilike(f"%{education.strip()}%"))

    if profession and profession.lower() != "all":
        filters.append(MemberProfile.profession.ilike(f"%{profession.strip()}%"))

    if marital_status and marital_status.lower() != "all":
        filters.append(MemberProfile.marital_status.ilike(f"%{marital_status.strip()}%"))

    if rasi and rasi.lower() != "all":
        filters.append(MemberProfile.rasi.ilike(f"%{rasi.strip()}%"))

    if nakshatra and nakshatra.lower() != "all":
        filters.append(MemberProfile.nakshatra.ilike(f"%{nakshatra.strip()}%"))

    if subscription_tier and subscription_tier.lower() != "all":
        filters.append(MemberProfile.subscription_tier == subscription_tier.lower())

    if age_min is not None:
        filters.append(MemberProfile.age >= age_min)

    if age_max is not None:
        filters.append(MemberProfile.age <= age_max)

    if is_verified is not None:
        filters.append(MemberProfile.is_verified.is_(is_verified))

    if is_premium is not None:
        filters.append(MemberProfile.is_premium.is_(is_premium))

    total = db.scalar(select(func.count(MemberProfile.id)).where(*filters)) or 0
    rows = db.scalars(
        select(MemberProfile)
        .where(*filters)
        .order_by(MemberProfile.created_at.desc())
        .offset((page - 1) * page_size)
        .limit(page_size)
    ).all()

    items = [ProfileOut.model_validate(p).model_dump(mode="json") for p in rows]
    return {"items": items, "total": total, "page": page, "page_size": page_size}


@router.post("/{profile_id}/verification/{decision}")
async def review_profile(profile_id: int, decision: str, principal: dict = Depends(tenant_principal), db: Session = Depends(get_db)):
    if decision not in {"approve", "reject", "flag"}:
        raise HTTPException(status_code=422, detail="Decision must be approve, reject, or flag")
    profile = _profile(db, principal["tenant_id"], profile_id)
    profile.verification_status = {"approve": "approved", "reject": "rejected", "flag": "flagged"}[decision]
    profile.is_verified = decision == "approve"
    action = {"approve": "profile_approved", "reject": "profile_rejected", "flag": "profile_flagged"}[decision]
    db.add(AuditEvent(actor_id=principal["id"], tenant_id=principal["tenant_id"], action=action, module="verification", record_id=str(profile_id)))
    db.commit()
    db.refresh(profile)
    await manager.publish(principal["tenant_id"], "profile.verification_reviewed", {"profile_id": profile_id, "status": profile.verification_status})
    return {"id": profile.id, "verification_status": profile.verification_status, "is_verified": profile.is_verified}


@router.post("", response_model=ProfileOut, status_code=status.HTTP_201_CREATED)
async def create_profile(body: ProfileCreate, principal: dict = Depends(tenant_principal), db: Session = Depends(get_db)):
    payload = body.model_dump()
    if not payload.get("matrimony_id"):
        payload["matrimony_id"] = f"TNM{10000 + (db.scalar(select(func.max(MemberProfile.id))) or 0) + 1}"
    profile = MemberProfile(tenant_id=principal["tenant_id"], **payload)
    db.add(profile)
    db.commit()
    db.refresh(profile)
    await manager.publish(principal["tenant_id"], "profile.created", {"profile_id": profile.id})
    return profile


@router.get("/{profile_id}", response_model=ProfileOut)
def get_profile(profile_id: int, principal: dict = Depends(tenant_principal), db: Session = Depends(get_db)):
    return _profile(db, principal["tenant_id"], profile_id)


@router.patch("/{profile_id}", response_model=ProfileOut)
async def update_profile(profile_id: int, body: ProfileUpdate, principal: dict = Depends(tenant_principal), db: Session = Depends(get_db)):
    profile = _profile(db, principal["tenant_id"], profile_id)
    for name, value in body.model_dump(exclude_unset=True).items():
        if value is not None:
            setattr(profile, name, value)
    db.add(AuditEvent(actor_id=principal["id"], tenant_id=principal["tenant_id"], action="profile_updated", module="profiles", record_id=str(profile_id)))
    db.commit()
    db.refresh(profile)
    await manager.publish(principal["tenant_id"], "profile.updated", {"profile_id": profile.id})
    return profile


@router.delete("/{profile_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_profile(profile_id: int, principal: dict = Depends(tenant_principal), db: Session = Depends(get_db)):
    profile = _profile(db, principal["tenant_id"], profile_id)
    db.delete(profile)
    db.add(AuditEvent(actor_id=principal["id"], tenant_id=principal["tenant_id"], action="profile_deleted", module="profiles", record_id=str(profile_id)))
    db.commit()
    await manager.publish(principal["tenant_id"], "profile.deleted", {"profile_id": profile_id})
    return None


@router.post("/{profile_id}/photos", status_code=201)
def upload_photo(profile_id: int, body: PhotoCreate, principal: dict = Depends(tenant_principal), db: Session = Depends(get_db)):
    _profile(db, principal["tenant_id"], profile_id)
    photo = ProfilePhoto(profile_id=profile_id, storage_key=body.storage_key)
    db.add(photo)
    db.commit()
    db.refresh(photo)
    return {"id": photo.id, "status": photo.status}


@router.get("/{profile_id}/photos/presigned-upload-url")
def get_photo_presigned_upload_url(
    profile_id: int,
    filename: str = "photo.jpg",
    content_type: str = "image/jpeg",
    principal: dict = Depends(tenant_principal),
    db: Session = Depends(get_db),
):
    """Generate a temporary AWS S3 presigned PUT URL for direct client file upload."""
    profile = _profile(db, principal["tenant_id"], profile_id)
    ext = filename.split(".")[-1] if "." in filename else "jpg"
    object_key = f"profiles/tenant_{principal['tenant_id']}/profile_{profile.id}/{uuid.uuid4().hex[:12]}.{ext}"

    data = generate_presigned_upload_url(object_key, content_type=content_type)
    return data


@router.post("/{profile_id}/photos/upload", status_code=status.HTTP_201_CREATED)
async def upload_photo_file(
    profile_id: int,
    file: UploadFile = File(...),
    principal: dict = Depends(tenant_principal),
    db: Session = Depends(get_db),
):
    """Upload a profile picture binary file directly to AWS S3 (or fallback storage)."""
    profile = _profile(db, principal["tenant_id"], profile_id)

    if file.content_type and not file.content_type.startswith("image/"):
        raise HTTPException(status_code=422, detail="Only image files (JPEG, PNG, WEBP) are supported")

    content_bytes = await file.read()
    if len(content_bytes) > 10 * 1024 * 1024:
        raise HTTPException(status_code=422, detail="Image file size exceeds maximum limit of 10MB")

    ext = (file.filename or "photo.jpg").split(".")[-1].lower()
    if ext not in {"jpg", "jpeg", "png", "webp"}:
        ext = "jpg"

    object_key = f"profiles/tenant_{principal['tenant_id']}/profile_{profile.id}/{uuid.uuid4().hex[:12]}.{ext}"
    public_url = upload_file_bytes(content_bytes, object_key, content_type=file.content_type or "image/jpeg")

    # Record photo in database
    photo = ProfilePhoto(profile_id=profile.id, storage_key=public_url, status="pending")
    db.add(photo)

    # Set as primary if profile has no primary photo
    if not profile.profile_photo:
        profile.profile_photo = public_url

    if not profile.photos_list:
        profile.photos_list = [public_url]
    else:
        profile.photos_list = list(profile.photos_list) + [public_url]

    db.add(AuditEvent(actor_id=principal["id"], tenant_id=principal["tenant_id"], action="photo_uploaded_s3", module="profiles", record_id=str(profile.id), details={"storage_key": object_key, "url": public_url}))
    db.commit()
    db.refresh(photo)

    return {
        "id": photo.id,
        "profile_id": profile.id,
        "storage_key": object_key,
        "public_url": public_url,
        "status": photo.status,
        "s3_configured": is_s3_configured(),
    }


@router.post("/{profile_id}/photos/{photo_id}/approve")
async def approve_photo(profile_id: int, photo_id: int, principal: dict = Depends(tenant_principal), db: Session = Depends(get_db)):
    _profile(db, principal["tenant_id"], profile_id)
    photo = db.scalar(select(ProfilePhoto).where(ProfilePhoto.id == photo_id, ProfilePhoto.profile_id == profile_id))
    if not photo:
        raise HTTPException(status_code=404, detail="Photo not found")
    photo.status, photo.reviewed_by = "approved", principal["id"]
    db.commit()
    await manager.publish(principal["tenant_id"], "photo.reviewed", {"profile_id": profile_id, "photo_id": photo_id, "status": "approved"})
    return {"id": photo.id, "status": photo.status}


@router.post("/{profile_id}/photos/{photo_id}/reject")
async def reject_photo(profile_id: int, photo_id: int, body: PhotoReview, principal: dict = Depends(tenant_principal), db: Session = Depends(get_db)):
    _profile(db, principal["tenant_id"], profile_id)
    photo = db.scalar(select(ProfilePhoto).where(ProfilePhoto.id == photo_id, ProfilePhoto.profile_id == profile_id))
    if not photo:
        raise HTTPException(status_code=404, detail="Photo not found")
    photo.status, photo.rejection_reason, photo.reviewed_by = "rejected", body.reason, principal["id"]
    db.commit()
    return {"id": photo.id, "status": photo.status}


@router.get("/{profile_id}/interactions")
def list_profile_interactions(profile_id: int, principal: dict = Depends(tenant_principal), db: Session = Depends(get_db)):
    """List all interactions (sent/received interests, shortlists, blocks) involving a profile."""
    tenant_id = principal["tenant_id"]
    _profile(db, tenant_id, profile_id)
    rows = db.scalars(
        select(ProfileInteraction).where(
            ProfileInteraction.tenant_id == tenant_id,
            or_(
                ProfileInteraction.from_profile_id == profile_id,
                ProfileInteraction.to_profile_id == profile_id,
            ),
        ).order_by(ProfileInteraction.updated_at.desc())
    ).all()
    return [
        {
            "id": r.id,
            "from_profile_id": r.from_profile_id,
            "to_profile_id": r.to_profile_id,
            "kind": r.kind,
            "status": r.status,
            "created_at": r.created_at.isoformat() if r.created_at else None,
            "updated_at": r.updated_at.isoformat() if r.updated_at else None,
        }
        for r in rows
    ]


@router.post("/{profile_id}/interactions", status_code=201)
def create_interaction(profile_id: int, body: InteractionCreate, principal: dict = Depends(tenant_principal), db: Session = Depends(get_db)):
    tenant_id = principal["tenant_id"]
    _profile(db, tenant_id, profile_id)
    _profile(db, tenant_id, body.to_profile_id)
    if profile_id == body.to_profile_id:
        raise HTTPException(status_code=422, detail="A profile cannot interact with itself")
    interaction = db.scalar(select(ProfileInteraction).where(ProfileInteraction.tenant_id == tenant_id, ProfileInteraction.from_profile_id == profile_id, ProfileInteraction.to_profile_id == body.to_profile_id))
    if interaction:
        interaction.kind, interaction.status = body.kind, "sent"
    else:
        interaction = ProfileInteraction(tenant_id=tenant_id, from_profile_id=profile_id, to_profile_id=body.to_profile_id, kind=body.kind)
        db.add(interaction)
    db.commit()
    db.refresh(interaction)
    return {"id": interaction.id, "kind": interaction.kind, "status": interaction.status}


@router.patch("/interactions/{interaction_id}")
def decide_interaction(interaction_id: int, body: InteractionDecision, principal: dict = Depends(tenant_principal), db: Session = Depends(get_db)):
    interaction = db.scalar(select(ProfileInteraction).where(ProfileInteraction.id == interaction_id, ProfileInteraction.tenant_id == principal["tenant_id"]))
    if not interaction:
        raise HTTPException(status_code=404, detail="Interaction not found")
    interaction.status = body.status
    db.commit()
    return {"id": interaction.id, "status": interaction.status}

