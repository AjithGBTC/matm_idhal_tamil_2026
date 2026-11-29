from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.v1.endpoints.tenant import tenant_principal
from app.core.database import get_db
from app.models import MemberProfile
from app.schemas.matrimony import MatchFilters, ProfileOut

router = APIRouter()

@router.post("/search", response_model=list[ProfileOut])
def search_profiles(filters: MatchFilters, principal: dict = Depends(tenant_principal), db: Session = Depends(get_db)):
    query = select(MemberProfile).where(MemberProfile.tenant_id == principal["tenant_id"], MemberProfile.is_active.is_(True))
    for field, value in (("religion", filters.religion), ("profession", filters.profession), ("city", filters.city), ("is_verified", filters.is_verified)):
        if value is not None: query = query.where(getattr(MemberProfile, field) == value)
    if filters.age_min is not None: query = query.where(MemberProfile.age >= filters.age_min)
    if filters.age_max is not None: query = query.where(MemberProfile.age <= filters.age_max)
    return list(db.scalars(query.order_by(MemberProfile.created_at.desc()).limit(100)))
