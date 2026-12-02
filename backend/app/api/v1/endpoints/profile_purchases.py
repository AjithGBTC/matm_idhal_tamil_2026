from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.v1.endpoints.tenant import tenant_principal
from app.core.database import get_db
from app.models import AuditEvent, MemberProfile, ProfileUnlockPurchase
from app.schemas.matrimony import ProfileUnlockPurchaseOut, SingleProfileUnlockRequest

router = APIRouter()


@router.get("", response_model=list[ProfileUnlockPurchaseOut])
def list_profile_unlock_purchases(principal: dict = Depends(tenant_principal), db: Session = Depends(get_db)):
    """List all individual profile view unlock transactions."""
    rows = db.scalars(
        select(ProfileUnlockPurchase)
        .where(ProfileUnlockPurchase.tenant_id == principal["tenant_id"])
        .order_by(ProfileUnlockPurchase.created_at.desc())
        .limit(100)
    ).all()
    return rows


@router.post("/unlock", response_model=ProfileUnlockPurchaseOut, status_code=status.HTTP_201_CREATED)
def purchase_individual_profile_unlock(body: SingleProfileUnlockRequest, principal: dict = Depends(tenant_principal), db: Session = Depends(get_db)):
    """Pay and unlock full view of a single individual profile."""
    tenant_id = principal["tenant_id"]
    buyer = db.scalar(select(MemberProfile).where(MemberProfile.id == body.buyer_profile_id, MemberProfile.tenant_id == tenant_id))
    target = db.scalar(select(MemberProfile).where(MemberProfile.id == body.target_profile_id, MemberProfile.tenant_id == tenant_id))

    if not buyer:
        raise HTTPException(status_code=404, detail="Buyer profile not found")
    if not target:
        raise HTTPException(status_code=404, detail="Target profile not found")
    if body.buyer_profile_id == body.target_profile_id:
        raise HTTPException(status_code=422, detail="A profile cannot purchase an unlock for itself")

    existing = db.scalar(
        select(ProfileUnlockPurchase)
        .where(
            ProfileUnlockPurchase.tenant_id == tenant_id,
            ProfileUnlockPurchase.buyer_profile_id == body.buyer_profile_id,
            ProfileUnlockPurchase.target_profile_id == body.target_profile_id,
            ProfileUnlockPurchase.status == "completed",
        )
    )
    if existing:
        return existing

    purchase = ProfileUnlockPurchase(
        tenant_id=tenant_id,
        buyer_profile_id=body.buyer_profile_id,
        target_profile_id=body.target_profile_id,
        amount_paise=body.amount_paise,
        payment_reference=body.payment_reference,
        status="completed",
    )
    db.add(purchase)
    db.add(AuditEvent(actor_id=principal["id"], tenant_id=tenant_id, action="individual_profile_unlocked", module="profile_purchases", record_id=str(body.target_profile_id), details={"buyer_id": body.buyer_profile_id, "amount_paise": body.amount_paise}))
    db.commit()
    db.refresh(purchase)
    return purchase


@router.get("/check-unlock/{buyer_id}/{target_id}")
def check_profile_unlock_status(buyer_id: int, target_id: int, principal: dict = Depends(tenant_principal), db: Session = Depends(get_db)):
    """Check if a specific profile view is unlocked for a user."""
    purchase = db.scalar(
        select(ProfileUnlockPurchase)
        .where(
            ProfileUnlockPurchase.tenant_id == principal["tenant_id"],
            ProfileUnlockPurchase.buyer_profile_id == buyer_id,
            ProfileUnlockPurchase.target_profile_id == target_id,
            ProfileUnlockPurchase.status == "completed",
        )
    )
    return {"unlocked": purchase is not None, "purchase_id": purchase.id if purchase else None}
