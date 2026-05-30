from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict

BookingStatus = Literal["pending", "approved", "rejected", "completed", "canceled"]


class BookingCreate(BaseModel):
    user_id: int
    equipment_id: int
    start_time: datetime
    end_time: datetime
    purpose: str | None = None


class BookingRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    user_id: int
    equipment_id: int
    start_time: datetime
    end_time: datetime
    status: BookingStatus
    purpose: str | None
    admin_comment: str | None
    created_at: datetime
    updated_at: datetime


class BookingCancel(BaseModel):
    admin_comment: str | None = None


class BookingAdminAction(BaseModel):
    admin_comment: str | None = None
