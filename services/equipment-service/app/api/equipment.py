from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import or_, select
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.models.equipment import Equipment
from app.schemas.equipment import (
    EquipmentCreate,
    EquipmentRead,
    EquipmentStatus,
    EquipmentUpdate,
)

router = APIRouter(prefix="/equipment", tags=["equipment"])


@router.post("", response_model=EquipmentRead, status_code=status.HTTP_201_CREATED)
def create_equipment(
    equipment_data: EquipmentCreate,
    db: Session = Depends(get_db),
) -> Equipment:
    equipment = Equipment(**equipment_data.model_dump())

    db.add(equipment)
    db.commit()
    db.refresh(equipment)

    return equipment


@router.get("", response_model=list[EquipmentRead])
def list_equipment(
    category: str | None = None,
    status: EquipmentStatus | None = None,
    limit: int = Query(default=50, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    db: Session = Depends(get_db),
) -> list[Equipment]:
    statement = select(Equipment)
    if category is not None:
        statement = statement.where(Equipment.category == category)
    if status is not None:
        statement = statement.where(Equipment.status == status)

    statement = statement.offset(offset).limit(limit)

    return list(db.scalars(statement).all())


@router.get("/search", response_model=list[EquipmentRead])
def search_equipment(
    q: str = Query(..., min_length=1),
    db: Session = Depends(get_db),
) -> list[Equipment]:
    search_term = f"%{q}%"
    statement = select(Equipment).where(
        or_(
            Equipment.name.ilike(search_term),
            Equipment.description.ilike(search_term),
        )
    )

    return list(db.scalars(statement).all())


@router.get("/{equipment_id}", response_model=EquipmentRead)
def get_equipment(equipment_id: int, db: Session = Depends(get_db)) -> Equipment:
    equipment = db.get(Equipment, equipment_id)
    if equipment is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Equipment not found.",
        )

    return equipment


@router.patch("/{equipment_id}", response_model=EquipmentRead)
def update_equipment(
    equipment_id: int,
    equipment_data: EquipmentUpdate,
    db: Session = Depends(get_db),
) -> Equipment:
    equipment = db.get(Equipment, equipment_id)
    if equipment is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Equipment not found.",
        )

    update_data = equipment_data.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(equipment, field, value)

    equipment.updated_at = datetime.now(timezone.utc)

    db.commit()
    db.refresh(equipment)

    return equipment


@router.delete("/{equipment_id}")
def delete_equipment(
    equipment_id: int,
    db: Session = Depends(get_db),
) -> dict[str, int | str]:
    equipment = db.get(Equipment, equipment_id)
    if equipment is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Equipment not found.",
        )

    db.delete(equipment)
    db.commit()

    return {"status": "deleted", "id": equipment_id}
