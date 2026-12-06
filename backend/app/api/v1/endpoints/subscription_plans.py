from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.v1.endpoints.master_data import _resolve_tenant_id
from app.api.v1.endpoints.tenant import tenant_principal
from app.core.database import get_db
from app.models import AuditEvent, MemberProfile, SubscriptionPlanItem
from app.schemas.matrimony import SubscriptionGrant, SubscriptionPlanItemCreate, SubscriptionPlanItemOut, SubscriptionPlanItemUpdate

router = APIRouter()


@router.get("", response_model=list[SubscriptionPlanItemOut])
def list_subscription_plans(tenant_id: int = Depends(_resolve_tenant_id), db: Session = Depends(get_db)):
    """List all matrimony membership subscription plans."""
    rows = db.scalars(
        select(SubscriptionPlanItem)
        .where(SubscriptionPlanItem.tenant_id == tenant_id)
        .order_by(SubscriptionPlanItem.price_paise, SubscriptionPlanItem.id)
    ).all()
    return rows


@router.post("", response_model=SubscriptionPlanItemOut, status_code=status.HTTP_201_CREATED)
def create_subscription_plan(body: SubscriptionPlanItemCreate, principal: dict = Depends(tenant_principal), db: Session = Depends(get_db)):
    """Create a new membership subscription plan."""
    item = SubscriptionPlanItem(tenant_id=principal["tenant_id"], **body.model_dump())
    db.add(item)
    db.add(AuditEvent(actor_id=principal["id"], tenant_id=principal["tenant_id"], action="subscription_plan_created", module="subscription_plans", details={"code": body.code, "name": body.name}))
    db.commit()
    db.refresh(item)
    return item


@router.put("/{plan_id}", response_model=SubscriptionPlanItemOut)
def update_subscription_plan(plan_id: int, body: SubscriptionPlanItemUpdate, principal: dict = Depends(tenant_principal), db: Session = Depends(get_db)):
    """Update an existing membership subscription plan."""
    item = db.scalar(select(SubscriptionPlanItem).where(SubscriptionPlanItem.id == plan_id, SubscriptionPlanItem.tenant_id == principal["tenant_id"]))
    if not item:
        raise HTTPException(status_code=404, detail="Subscription plan not found")
    for field, value in body.model_dump(exclude_unset=True).items():
        setattr(item, field, value)
    db.add(AuditEvent(actor_id=principal["id"], tenant_id=principal["tenant_id"], action="subscription_plan_updated", module="subscription_plans", record_id=str(plan_id)))
    db.commit()
    db.refresh(item)
    return item


@router.delete("/{plan_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_subscription_plan(plan_id: int, principal: dict = Depends(tenant_principal), db: Session = Depends(get_db)):
    """Delete a membership subscription plan."""
    item = db.scalar(select(SubscriptionPlanItem).where(SubscriptionPlanItem.id == plan_id, SubscriptionPlanItem.tenant_id == principal["tenant_id"]))
    if not item:
        raise HTTPException(status_code=404, detail="Subscription plan not found")
    db.delete(item)
    db.add(AuditEvent(actor_id=principal["id"], tenant_id=principal["tenant_id"], action="subscription_plan_deleted", module="subscription_plans", record_id=str(plan_id)))
    db.commit()
    return None


@router.post("/assign/{profile_id}")
def assign_subscription_to_profile(profile_id: int, body: SubscriptionGrant, principal: dict = Depends(tenant_principal), db: Session = Depends(get_db)):
    """Assign a subscription tier to a specific member profile."""
    profile = db.scalar(select(MemberProfile).where(MemberProfile.id == profile_id, MemberProfile.tenant_id == principal["tenant_id"]))
    if not profile:
        raise HTTPException(status_code=404, detail="Profile not found")
    profile.subscription_tier = body.plan_type
    profile.contact_views_remaining = body.contact_views
    profile.is_premium = body.plan_type.lower() != "free"
    db.add(AuditEvent(actor_id=principal["id"], tenant_id=principal["tenant_id"], action="subscription_assigned", module="subscription_plans", record_id=str(profile_id), details={"plan_type": body.plan_type}))
    db.commit()
    return {"success": True, "profile_id": profile.id, "subscription_tier": profile.subscription_tier, "contact_views_remaining": profile.contact_views_remaining}
