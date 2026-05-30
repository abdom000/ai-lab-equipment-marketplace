from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.models.notification import Notification
from app.schemas.notification import (
    NotificationCreate,
    NotificationRead,
    NotificationStatusUpdate,
)

router = APIRouter(prefix="/notifications", tags=["notifications"])


@router.post("/send", response_model=NotificationRead, status_code=status.HTTP_201_CREATED)
def create_notification(
    notification_data: NotificationCreate,
    db: Session = Depends(get_db),
) -> Notification:
    notification = Notification(
        **notification_data.model_dump(),
        status="pending",
    )

    db.add(notification)
    db.commit()
    db.refresh(notification)

    return notification


@router.get("/user/{user_id}", response_model=list[NotificationRead])
def get_user_notifications(
    user_id: int,
    limit: int = Query(default=50, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    db: Session = Depends(get_db),
) -> list[Notification]:
    statement = (
        select(Notification)
        .where(Notification.user_id == user_id)
        .offset(offset)
        .limit(limit)
    )

    return list(db.scalars(statement).all())


@router.get("/{notification_id}", response_model=NotificationRead)
def get_notification(
    notification_id: int,
    db: Session = Depends(get_db),
) -> Notification:
    notification = db.get(Notification, notification_id)
    if notification is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Notification not found.",
        )

    return notification


@router.patch("/{notification_id}/status", response_model=NotificationRead)
def update_notification_status(
    notification_id: int,
    status_data: NotificationStatusUpdate,
    db: Session = Depends(get_db),
) -> Notification:
    notification = db.get(Notification, notification_id)
    if notification is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Notification not found.",
        )

    notification.status = status_data.status
    if status_data.status == "sent":
        notification.sent_at = datetime.now(timezone.utc)

    db.commit()
    db.refresh(notification)

    return notification
