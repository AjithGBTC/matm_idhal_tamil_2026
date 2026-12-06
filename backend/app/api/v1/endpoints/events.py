from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.v1.endpoints.master_data import _resolve_tenant_id
from app.api.v1.endpoints.tenant import tenant_principal
from app.core.database import get_db
from app.models import AuditEvent, MatrimonyEventItem
from app.schemas.matrimony import MatrimonyEventCreate, MatrimonyEventOut

router = APIRouter()


@router.get("", response_model=list[MatrimonyEventOut])
def list_matrimony_events(tenant_id: int = Depends(_resolve_tenant_id), db: Session = Depends(get_db)):
    """List all matrimony events."""
    rows = db.scalars(
        select(MatrimonyEventItem)
        .where(MatrimonyEventItem.tenant_id == tenant_id)
        .order_by(MatrimonyEventItem.created_at.desc())
    ).all()
    return rows


@router.post("", response_model=MatrimonyEventOut, status_code=status.HTTP_201_CREATED)
def create_matrimony_event(body: MatrimonyEventCreate, principal: dict = Depends(tenant_principal), db: Session = Depends(get_db)):
    """Create a new matrimony event."""
    item = MatrimonyEventItem(tenant_id=principal["tenant_id"], **body.model_dump())
    db.add(item)
    db.add(AuditEvent(actor_id=principal["id"], tenant_id=principal["tenant_id"], action="matrimony_event_created", module="events", details={"title": body.title}))
    db.commit()
    db.refresh(item)
    return item


@router.put("/{event_id}", response_model=MatrimonyEventOut)
def update_matrimony_event(event_id: int, body: MatrimonyEventCreate, principal: dict = Depends(tenant_principal), db: Session = Depends(get_db)):
    """Update a matrimony event."""
    item = db.scalar(select(MatrimonyEventItem).where(MatrimonyEventItem.id == event_id, MatrimonyEventItem.tenant_id == principal["tenant_id"]))
    if not item:
        raise HTTPException(status_code=404, detail="Event not found")
    for field, value in body.model_dump().items():
        setattr(item, field, value)
    db.add(AuditEvent(actor_id=principal["id"], tenant_id=principal["tenant_id"], action="matrimony_event_updated", module="events", record_id=str(event_id)))
    db.commit()
    db.refresh(item)
    return item


@router.delete("/{event_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_matrimony_event(event_id: int, principal: dict = Depends(tenant_principal), db: Session = Depends(get_db)):
    """Delete a matrimony event."""
    item = db.scalar(select(MatrimonyEventItem).where(MatrimonyEventItem.id == event_id, MatrimonyEventItem.tenant_id == principal["tenant_id"]))
    if not item:
        raise HTTPException(status_code=404, detail="Event not found")
    db.delete(item)
    db.add(AuditEvent(actor_id=principal["id"], tenant_id=principal["tenant_id"], action="matrimony_event_deleted", module="events", record_id=str(event_id)))
    db.commit()
    return None
