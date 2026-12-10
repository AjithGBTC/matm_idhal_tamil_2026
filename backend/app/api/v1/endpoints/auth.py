from datetime import datetime, timedelta, timezone
import hashlib

import jwt
from fastapi import APIRouter, Depends, HTTPException, Request, status
from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session

from app.api.dependencies import get_current_principal
from app.core.config import settings
from app.core.database import get_db
from app.core.security import create_access_token, create_refresh_token, hash_password, verify_password
from app.models import AdminUser, AuditEvent, MemberProfile, Tenant
from app.models.entities import RefreshSession
from app.schemas.auth import LoginRequest, MemberLoginRequest, MemberRegisterRequest, RefreshRequest, TokenResponse
from app.schemas.matrimony import ProfileOut

router = APIRouter()


def issue_tokens(db: Session, user: AdminUser) -> TokenResponse:
    refresh, digest, expires = create_refresh_token()
    db.add(RefreshSession(admin_user_id=user.id, token_hash=digest, expires_at=expires))
    access = create_access_token(str(user.id), user.role, user.tenant_id, user.permissions)
    return TokenResponse(access_token=access, refresh_token=refresh, expires_in=settings.access_token_minutes * 60)


def _authenticate(body: LoginRequest, request: Request, db: Session, allowed_roles: set[str] | None = None):
    user = db.scalar(select(AdminUser).where(AdminUser.email == body.email.lower()))
    now = datetime.now(timezone.utc)
    locked = user.locked_until if user else None
    if locked and locked.tzinfo is None:
        locked = locked.replace(tzinfo=timezone.utc)
    if user is None or not user.is_active or (allowed_roles is not None and user.role not in allowed_roles) or (locked and locked > now) or not verify_password(body.password.get_secret_value(), user.password_hash):
        if user:
            user.failed_login_attempts += 1
            if user.failed_login_attempts >= 5:
                user.locked_until = now + timedelta(minutes=15)
            db.add(AuditEvent(actor_id=user.id, tenant_id=user.tenant_id, action="login_failed", module="authentication", ip_address=request.client.host if request.client else None))
            db.commit()
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid email or password")
    user.failed_login_attempts = 0
    user.locked_until = None
    db.add(AuditEvent(actor_id=user.id, tenant_id=user.tenant_id, action="login_succeeded", module="authentication", ip_address=request.client.host if request.client else None))
    response = issue_tokens(db, user)
    db.commit()
    return response


@router.post("/login", response_model=TokenResponse)
def login(body: LoginRequest, request: Request, db: Session = Depends(get_db)):
    return _authenticate(body, request, db)


@router.post("/super-admin/login", response_model=TokenResponse)
def super_admin_login(body: LoginRequest, request: Request, db: Session = Depends(get_db)):
    return _authenticate(body, request, db, {"super_admin"})


@router.post("/tenant/login", response_model=TokenResponse)
def tenant_login(body: LoginRequest, request: Request, db: Session = Depends(get_db)):
    return _authenticate(body, request, db, {"tenant_admin", "manager", "profile_moderator", "payment_manager", "support_staff", "matrimony_agent"})


def _get_or_create_tenant(db: Session) -> Tenant:
    tenant = db.scalar(select(Tenant).limit(1))
    if not tenant:
        tenant = Tenant(
            business_name="TN Matrimony Premium",
            owner_name="Administrator",
            email="admin@matrimony.com",
            mobile="+91 9876543210",
            district="Chennai",
            domain="tnmatrimony.com",
            status="active",
        )
        db.add(tenant)
        db.commit()
        db.refresh(tenant)
    return tenant


# MOBILE MEMBER AUTHENTICATION ENDPOINTS
@router.post("/member-register", status_code=status.HTTP_201_CREATED)
def member_register(body: MemberRegisterRequest, db: Session = Depends(get_db)):
    """Register a new mobile member with Mobile Number, Password, and Confirm Password."""
    if body.password != body.confirm_password:
        raise HTTPException(status_code=422, detail="Password and Confirm Password do not match")

    tenant = _get_or_create_tenant(db)

    # Clean mobile number search
    clean_mobile = body.mobile.strip().replace(" ", "").replace("-", "")
    existing = db.scalar(
        select(MemberProfile).where(
            MemberProfile.tenant_id == tenant.id,
            or_(MemberProfile.mobile == clean_mobile, MemberProfile.mobile == body.mobile.strip())
        )
    )
    if existing:
        raise HTTPException(status_code=409, detail="Mobile number is already registered. Please log in with your password.")

    matrimony_id = f"TNM{10000 + (db.scalar(select(func.max(MemberProfile.id))) or 0) + 1}"
    pwd_hash = hash_password(body.password)

    profile = MemberProfile(
        tenant_id=tenant.id,
        matrimony_id=matrimony_id,
        full_name=body.full_name.strip(),
        mobile=clean_mobile,
        password_hash=pwd_hash,
        gender=body.gender,
        profile_created_by=body.profile_created_by,
        religion=body.religion or "Not mentioned",
        caste=body.caste or "Not mentioned",
        community=body.caste or "Not mentioned",
        sub_community="Not mentioned",
        education="Not mentioned",
        college="Not mentioned",
        profession="Not mentioned",
        company="Not mentioned",
        employment_type="Not mentioned",
        work_location="Not mentioned",
        annual_income="Not mentioned",
        district=body.district or "Not mentioned",
        native_district=body.district or "Not mentioned",
        country="India",
        state="Tamil Nadu",
        taluk="Not mentioned",
        native_place="Not mentioned",
        current_location="Not mentioned",
        city="Not mentioned",
        father_name="Not mentioned",
        father_occupation="Not mentioned",
        mother_name="Not mentioned",
        mother_occupation="Not mentioned",
        family_type="Not mentioned",
        family_status="Not mentioned",
        family_values="Not mentioned",
        food_habits="Not mentioned",
        about_me="Not mentioned",
        partner_expectations="Not mentioned",
        rasi="Not mentioned",
        nakshatra="Not mentioned",
        padham="Not mentioned",
        lagnam="Not mentioned",
        dosham="Not mentioned",
        birth_time="Not mentioned",
        birth_place="Not mentioned",
        age=body.age or 25,
        verification_status="pending",
        is_verified=False,
        is_active=True,
        is_premium=False,
        subscription_tier="free",
        contact_views_remaining=0,
    )
    db.add(profile)
    db.commit()
    db.refresh(profile)

    # Issue access token
    access = create_access_token(str(profile.id), "member", tenant.id, ["member.view", "member.edit"])
    return {
        "access_token": access,
        "token_type": "bearer",
        "profile": ProfileOut.model_validate(profile).model_dump(mode="json"),
    }


@router.post("/member-login")
def member_login(body: MemberLoginRequest, db: Session = Depends(get_db)):
    """Log in a mobile member using Mobile Number & Password."""
    tenant = _get_or_create_tenant(db)

    clean_mobile = body.mobile.strip().replace(" ", "").replace("-", "")
    profile = db.scalar(
        select(MemberProfile).where(
            MemberProfile.tenant_id == tenant.id,
            or_(MemberProfile.mobile == clean_mobile, MemberProfile.mobile == body.mobile.strip())
        )
    )

    if not profile:
        raise HTTPException(status_code=401, detail="Mobile number is not registered. Please register first.")

    if not profile.password_hash or not verify_password(body.password, profile.password_hash):
        raise HTTPException(status_code=401, detail="Incorrect mobile number or password.")

    if not profile.is_active:
        raise HTTPException(status_code=403, detail="Your profile account has been suspended or blocked.")

    access = create_access_token(str(profile.id), "member", tenant.id, ["member.view", "member.edit"])
    return {
        "access_token": access,
        "token_type": "bearer",
        "profile": ProfileOut.model_validate(profile).model_dump(mode="json"),
    }


@router.post("/refresh", response_model=TokenResponse)
def refresh(body: RefreshRequest, db: Session = Depends(get_db)):
    digest = hashlib.sha256(body.refresh_token.encode()).hexdigest()
    session = db.scalar(select(RefreshSession).where(RefreshSession.token_hash == digest).with_for_update())
    now = datetime.now(timezone.utc)
    expires_at = session.expires_at if session else None
    if expires_at and expires_at.tzinfo is None:
        expires_at = expires_at.replace(tzinfo=timezone.utc)
    user = db.get(AdminUser, session.admin_user_id) if session else None
    if session is None or session.revoked_at is not None or expires_at <= now or user is None or not user.is_active:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid or expired refresh token")
    session.revoked_at = now
    response = issue_tokens(db, user)
    db.commit()
    return response


@router.post("/logout", status_code=status.HTTP_204_NO_CONTENT)
def logout(body: RefreshRequest, principal: dict = Depends(get_current_principal), db: Session = Depends(get_db)):
    digest = hashlib.sha256(body.refresh_token.encode()).hexdigest()
    session = db.scalar(select(RefreshSession).where(RefreshSession.token_hash == digest, RefreshSession.admin_user_id == principal["id"]))
    if session and session.revoked_at is None:
        session.revoked_at = datetime.now(timezone.utc)
        db.commit()


@router.get("/me")
def get_me(principal: dict = Depends(get_current_principal)):
    return principal
