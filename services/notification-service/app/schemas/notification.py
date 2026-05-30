from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, EmailStr

NotificationStatus = Literal["pending", "sent", "failed"]
NotificationType = Literal[
    "booking_created",
    "booking_approved",
    "booking_rejected",
    "booking_canceled",
    "booking_reminder",
]


class NotificationCreate(BaseModel):
    user_id: int
    booking_id: int | None = None
    type: NotificationType
    recipient_email: EmailStr
    subject: str
    body: str


class NotificationRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    user_id: int
    booking_id: int | None
    type: NotificationType
    recipient_email: EmailStr
    subject: str
    body: str
    status: NotificationStatus
    created_at: datetime
    sent_at: datetime | None


class NotificationStatusUpdate(BaseModel):
    status: NotificationStatus
