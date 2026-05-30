from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.models.booking import Booking
from app.schemas.booking import (
    BookingAdminAction,
    BookingCancel,
    BookingCreate,
    BookingRead,
    BookingStatus,
)
from app.services.events import publish_booking_created

router = APIRouter(prefix="/bookings", tags=["bookings"])
admin_router = APIRouter(prefix="/admin/bookings", tags=["admin-bookings"])

ACTIVE_BOOKING_STATUSES = ("pending", "approved")


@router.post("", response_model=BookingRead, status_code=status.HTTP_201_CREATED)
def create_booking(
    booking_data: BookingCreate,
    db: Session = Depends(get_db),
) -> Booking:
    if booking_data.start_time >= booking_data.end_time:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="start_time must be before end_time.",
        )

    conflict_statement = select(Booking).where(
        Booking.equipment_id == booking_data.equipment_id,
        Booking.status.in_(ACTIVE_BOOKING_STATUSES),
        booking_data.start_time < Booking.end_time,
        booking_data.end_time > Booking.start_time,
    )
    conflicting_booking = db.scalar(conflict_statement)
    if conflicting_booking is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Equipment is already booked for the requested time range.",
        )

    booking = Booking(**booking_data.model_dump(), status="pending")

    db.add(booking)
    db.commit()
    db.refresh(booking)
    publish_booking_created(booking)

    return booking


@admin_router.patch("/{booking_id}/approve", response_model=BookingRead)
def approve_booking(
    booking_id: int,
    action_data: BookingAdminAction,
    db: Session = Depends(get_db),
) -> Booking:
    booking = db.get(Booking, booking_id)
    if booking is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Booking not found.",
        )

    if booking.status != "pending":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Only pending bookings can be approved.",
        )

    conflict_statement = select(Booking).where(
        Booking.id != booking.id,
        Booking.equipment_id == booking.equipment_id,
        Booking.status == "approved",
        booking.start_time < Booking.end_time,
        booking.end_time > Booking.start_time,
    )
    conflicting_booking = db.scalar(conflict_statement)
    if conflicting_booking is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Another approved booking already overlaps this time range.",
        )

    booking.status = "approved"
    if action_data.admin_comment is not None:
        booking.admin_comment = action_data.admin_comment
    booking.updated_at = datetime.now(timezone.utc)

    db.commit()
    db.refresh(booking)

    return booking


@admin_router.patch("/{booking_id}/reject", response_model=BookingRead)
def reject_booking(
    booking_id: int,
    action_data: BookingAdminAction,
    db: Session = Depends(get_db),
) -> Booking:
    booking = db.get(Booking, booking_id)
    if booking is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Booking not found.",
        )

    if booking.status != "pending":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Only pending bookings can be rejected.",
        )

    booking.status = "rejected"
    if action_data.admin_comment is not None:
        booking.admin_comment = action_data.admin_comment
    booking.updated_at = datetime.now(timezone.utc)

    db.commit()
    db.refresh(booking)

    return booking


@admin_router.patch("/{booking_id}/complete", response_model=BookingRead)
def complete_booking(
    booking_id: int,
    action_data: BookingAdminAction,
    db: Session = Depends(get_db),
) -> Booking:
    booking = db.get(Booking, booking_id)
    if booking is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Booking not found.",
        )

    if booking.status != "approved":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Only approved bookings can be completed.",
        )

    booking.status = "completed"
    if action_data.admin_comment is not None:
        booking.admin_comment = action_data.admin_comment
    booking.updated_at = datetime.now(timezone.utc)

    db.commit()
    db.refresh(booking)

    return booking


@router.get("", response_model=list[BookingRead])
def list_bookings(
    user_id: int | None = None,
    equipment_id: int | None = None,
    status: BookingStatus | None = None,
    limit: int = Query(default=50, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    db: Session = Depends(get_db),
) -> list[Booking]:
    statement = select(Booking)
    if user_id is not None:
        statement = statement.where(Booking.user_id == user_id)
    if equipment_id is not None:
        statement = statement.where(Booking.equipment_id == equipment_id)
    if status is not None:
        statement = statement.where(Booking.status == status)

    statement = statement.offset(offset).limit(limit)

    return list(db.scalars(statement).all())


@router.get("/{booking_id}", response_model=BookingRead)
def get_booking(booking_id: int, db: Session = Depends(get_db)) -> Booking:
    booking = db.get(Booking, booking_id)
    if booking is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Booking not found.",
        )

    return booking


@router.patch("/{booking_id}/cancel", response_model=BookingRead)
def cancel_booking(
    booking_id: int,
    cancel_data: BookingCancel,
    db: Session = Depends(get_db),
) -> Booking:
    booking = db.get(Booking, booking_id)
    if booking is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Booking not found.",
        )

    if booking.status not in ACTIVE_BOOKING_STATUSES:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Only pending or approved bookings can be canceled.",
        )

    booking.status = "canceled"
    if cancel_data.admin_comment is not None:
        booking.admin_comment = cancel_data.admin_comment
    booking.updated_at = datetime.now(timezone.utc)

    db.commit()
    db.refresh(booking)

    return booking
