# Booking Rules

Bookings reserve equipment for a specific user and time range.

A booking request must have a start time before its end time.
The booking service prevents overlapping pending or approved bookings for the same equipment.

New bookings start with pending status.
Bookings can later be approved, rejected, completed, or canceled.

Canceled, rejected, and completed bookings do not block future booking requests.
