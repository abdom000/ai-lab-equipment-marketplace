from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict

EquipmentStatus = Literal["available", "unavailable", "under_maintenance"]


class EquipmentCreate(BaseModel):
    name: str
    category: str
    description: str
    image_url: str | None = None
    status: EquipmentStatus = "available"
    location: str | None = None
    usage_rules: str | None = None


class EquipmentUpdate(BaseModel):
    name: str | None = None
    category: str | None = None
    description: str | None = None
    image_url: str | None = None
    status: EquipmentStatus | None = None
    location: str | None = None
    usage_rules: str | None = None


class EquipmentRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    category: str
    description: str
    image_url: str | None
    status: EquipmentStatus
    location: str | None
    usage_rules: str | None
    created_at: datetime
    updated_at: datetime
