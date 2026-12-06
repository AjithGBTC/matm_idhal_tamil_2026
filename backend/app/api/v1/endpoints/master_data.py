from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.dependencies import bearer
from app.api.v1.endpoints.tenant import tenant_principal
from app.core.database import get_db
from app.core.security import decode_access_token
from app.models import AuditEvent, MasterDropdown, Tenant
from app.schemas.matrimony import MasterDropdownCreate, MasterDropdownOut, MasterDropdownUpdate

router = APIRouter()


def _resolve_tenant_id(credentials: HTTPAuthorizationCredentials | None = Depends(bearer), db: Session = Depends(get_db)) -> int:
    if credentials:
        try:
            claims = decode_access_token(credentials.credentials)
            if claims.get("tenant_id"):
                return int(claims["tenant_id"])
        except Exception:
            pass
    first_tenant = db.scalar(select(Tenant).order_by(Tenant.id).limit(1))
    return first_tenant.id if first_tenant else 1


@router.get("", response_model=dict[str, list[MasterDropdownOut]])
def get_all_master_dropdowns(tenant_id: int = Depends(_resolve_tenant_id), db: Session = Depends(get_db)):
    """Return all master dropdown options grouped by category."""
    rows = db.scalars(
        select(MasterDropdown)
        .where(MasterDropdown.tenant_id == tenant_id)
        .order_by(MasterDropdown.category, MasterDropdown.display_order, MasterDropdown.id)
    ).all()

    result: dict[str, list[MasterDropdownOut]] = {}
    for row in rows:
        cat = row.category
        if cat not in result:
            result[cat] = []
        result[cat].append(row)
    return result


@router.get("/{category}", response_model=list[MasterDropdownOut])
def get_master_category(category: str, tenant_id: int = Depends(_resolve_tenant_id), db: Session = Depends(get_db)):
    """Return dropdown options for a specific category."""
    rows = db.scalars(
        select(MasterDropdown)
        .where(MasterDropdown.tenant_id == tenant_id, MasterDropdown.category == category)
        .order_by(MasterDropdown.display_order, MasterDropdown.id)
    ).all()
    return rows


@router.post("", response_model=MasterDropdownOut, status_code=status.HTTP_201_CREATED)
def create_master_dropdown_item(body: MasterDropdownCreate, principal: dict = Depends(tenant_principal), db: Session = Depends(get_db)):
    """Add a new dropdown option item to a master category."""
    item = MasterDropdown(tenant_id=principal["tenant_id"], **body.model_dump())
    db.add(item)
    db.add(AuditEvent(actor_id=principal["id"], tenant_id=principal["tenant_id"], action="master_dropdown_created", module="master_data", details={"category": body.category, "code": body.code, "label": body.label}))
    db.commit()
    db.refresh(item)
    return item


@router.put("/{item_id}", response_model=MasterDropdownOut)
def update_master_dropdown_item(item_id: int, body: MasterDropdownUpdate, principal: dict = Depends(tenant_principal), db: Session = Depends(get_db)):
    """Update a master dropdown option item."""
    item = db.scalar(select(MasterDropdown).where(MasterDropdown.id == item_id, MasterDropdown.tenant_id == principal["tenant_id"]))
    if not item:
        raise HTTPException(status_code=404, detail="Master dropdown item not found")
    for field, value in body.model_dump(exclude_unset=True).items():
        setattr(item, field, value)
    db.add(AuditEvent(actor_id=principal["id"], tenant_id=principal["tenant_id"], action="master_dropdown_updated", module="master_data", record_id=str(item_id)))
    db.commit()
    db.refresh(item)
    return item


@router.delete("/{item_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_master_dropdown_item(item_id: int, principal: dict = Depends(tenant_principal), db: Session = Depends(get_db)):
    """Delete a master dropdown option item."""
    item = db.scalar(select(MasterDropdown).where(MasterDropdown.id == item_id, MasterDropdown.tenant_id == principal["tenant_id"]))
    if not item:
        raise HTTPException(status_code=404, detail="Master dropdown item not found")
    db.delete(item)
    db.add(AuditEvent(actor_id=principal["id"], tenant_id=principal["tenant_id"], action="master_dropdown_deleted", module="master_data", record_id=str(item_id)))
    db.commit()
    return None
