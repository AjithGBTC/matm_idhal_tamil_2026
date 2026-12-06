from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.v1.endpoints.master_data import _resolve_tenant_id
from app.api.v1.endpoints.tenant import tenant_principal
from app.core.database import get_db
from app.models import AstrologerItem, AuditEvent
from app.schemas.matrimony import AstrologerCreate, AstrologerOut

router = APIRouter()


@router.get("", response_model=list[AstrologerOut])
def list_astrologers(tenant_id: int = Depends(_resolve_tenant_id), db: Session = Depends(get_db)):
    """List all astrologers."""
    rows = db.scalars(
        select(AstrologerItem)
        .where(AstrologerItem.tenant_id == tenant_id)
        .order_by(AstrologerItem.created_at.desc())
    ).all()
    return rows


@router.post("", response_model=AstrologerOut, status_code=status.HTTP_201_CREATED)
def create_astrologer(body: AstrologerCreate, principal: dict = Depends(tenant_principal), db: Session = Depends(get_db)):
    """Create a new astrologer profile."""
    item = AstrologerItem(tenant_id=principal["tenant_id"], **body.model_dump())
    db.add(item)
    db.add(AuditEvent(actor_id=principal["id"], tenant_id=principal["tenant_id"], action="astrologer_created", module="astrologers", details={"name": body.name}))
    db.commit()
    db.refresh(item)
    return item


@router.put("/{astrologer_id}", response_model=AstrologerOut)
def update_astrologer(astrologer_id: int, body: AstrologerCreate, principal: dict = Depends(tenant_principal), db: Session = Depends(get_db)):
    """Update an astrologer profile."""
    item = db.scalar(select(AstrologerItem).where(AstrologerItem.id == astrologer_id, AstrologerItem.tenant_id == principal["tenant_id"]))
    if not item:
        raise HTTPException(status_code=404, detail="Astrologer not found")
    for field, value in body.model_dump().items():
        setattr(item, field, value)
    db.add(AuditEvent(actor_id=principal["id"], tenant_id=principal["tenant_id"], action="astrologer_updated", module="astrologers", record_id=str(astrologer_id)))
    db.commit()
    db.refresh(item)
    return item


@router.delete("/{astrologer_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_astrologer(astrologer_id: int, principal: dict = Depends(tenant_principal), db: Session = Depends(get_db)):
    """Delete an astrologer profile."""
    item = db.scalar(select(AstrologerItem).where(AstrologerItem.id == astrologer_id, AstrologerItem.tenant_id == principal["tenant_id"]))
    if not item:
        raise HTTPException(status_code=404, detail="Astrologer not found")
    db.delete(item)
    db.add(AuditEvent(actor_id=principal["id"], tenant_id=principal["tenant_id"], action="astrologer_deleted", module="astrologers", record_id=str(astrologer_id)))
    db.commit()
    return None
