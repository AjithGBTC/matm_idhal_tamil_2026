from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.api.dependencies import get_current_principal
from app.core.database import get_db
from app.models import AdminUser, MemberProfile, ProfilePhoto, Tenant, TenantSubscription

router = APIRouter()


def _platform_scope(principal: dict, db: Session) -> int:
    """Return the one internal data scope used by this single-platform install.

    Historical schema fields retain this ID for referential integrity, but it is
    never exposed as a customer or admin setup concept.
    """
    if principal["tenant_id"] is not None:
        return principal["tenant_id"]
    platform = db.scalar(select(Tenant).order_by(Tenant.id).limit(1))
    if platform is None:
        platform = Tenant(
            business_name="MM TM Matrimony",
            owner_name=principal["email"],
            email=principal["email"],
            mobile="0000000000",
            district="Tamil Nadu",
            status="active",
        )
        db.add(platform)
        try:
            db.commit()
            db.refresh(platform)
        except IntegrityError:
            # The dashboard and configuration requests can arrive together on
            # first login. Another request may have created the same internal
            # record while this transaction was in progress.
            db.rollback()
            platform = db.scalar(select(Tenant).order_by(Tenant.id).limit(1))
            if platform is None:
                raise
    return platform.id


def tenant_principal(principal: dict = Depends(get_current_principal), db: Session = Depends(get_db)) -> dict:
    if (
        "*" not in principal["permissions"]
        and "tenant.dashboard.view" not in principal["permissions"]
        and "member.view" not in principal["permissions"]
        and principal.get("role") != "member"
    ):
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Insufficient permission")
    return {**principal, "tenant_id": _platform_scope(principal, db)}


@router.get("/dashboard")
def tenant_dashboard(principal: dict = Depends(tenant_principal), db: Session = Depends(get_db)):
    if principal.get("role") == "member" or ("*" not in principal["permissions"] and "tenant.dashboard.view" not in principal["permissions"]):
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Admin dashboard access required")
    tenant_id = principal["tenant_id"]
    tenant = db.scalar(select(Tenant).where(Tenant.id == tenant_id))
    if tenant is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Tenant not found")
    staff_count = db.scalar(select(func.count(AdminUser.id)).where(AdminUser.tenant_id == tenant_id)) or 0
    subscriptions = db.scalar(select(func.count(TenantSubscription.id)).where(TenantSubscription.tenant_id == tenant_id, TenantSubscription.status.in_(["active", "trial"]))) or 0
    total_profiles = db.scalar(select(func.count(MemberProfile.id)).where(MemberProfile.tenant_id == tenant_id)) or 0
    active_profiles = db.scalar(select(func.count(MemberProfile.id)).where(MemberProfile.tenant_id == tenant_id, MemberProfile.is_active.is_(True))) or 0
    pending_profiles = db.scalar(select(func.count(MemberProfile.id)).where(MemberProfile.tenant_id == tenant_id, MemberProfile.verification_status == "pending")) or 0
    verified_profiles = db.scalar(select(func.count(MemberProfile.id)).where(MemberProfile.tenant_id == tenant_id, MemberProfile.is_verified.is_(True))) or 0
    pending_photos = db.scalar(select(func.count(ProfilePhoto.id)).join(MemberProfile).where(MemberProfile.tenant_id == tenant_id, ProfilePhoto.status == "pending")) or 0
    return {
        "tenant": {"id": tenant.id, "business_name": tenant.business_name, "status": tenant.status},
        "staff_count": staff_count, "subscriptions": subscriptions,
        "profiles": {"total": total_profiles, "active": active_profiles, "pending": pending_profiles, "verified": verified_profiles, "pending_photos": pending_photos},
    }
