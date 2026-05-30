# Event-Driven Design

## 1. Purpose

Kafka is planned as a future extension for the AI-Powered Lab Equipment Booking Marketplace. The purpose of introducing Kafka is to decouple services and support event-driven communication between microservices.

In the current MVP, services communicate through direct HTTP APIs and local service endpoints. A future event-driven architecture would allow services to publish business events and let other services react to those events asynchronously.

## 2. Why Kafka

Kafka is useful for this project because it supports:

- Event history
- Audit trail
- Multiple consumers
- Notification triggers
- Future analytics
- Asynchronous communication between services

For example, when a booking is approved, the Booking Service can publish a `BookingApproved` event. The Notification Service can consume that event and create a notification record without requiring the Booking Service to call it directly.

## 3. Planned Kafka Topics

The planned Kafka topics are:

- `user.events`
- `equipment.events`
- `booking.events`
- `notification.events`
- `ai.events`

Each topic groups events by business domain. This keeps event streams organized and easier to consume.

## 4. Planned Event Types

Planned event types include:

- `UserRegistered`
- `EquipmentCreated`
- `EquipmentUpdated`
- `EquipmentStatusChanged`
- `BookingRequested`
- `BookingApproved`
- `BookingRejected`
- `BookingCanceled`
- `BookingCompleted`
- `NotificationRequested`
- `NotificationSent`
- `NotificationFailed`
- `AIRecommendationRequested`

## 5. Example Event Payloads

### BookingRequested

```json
{
  "event_type": "BookingRequested",
  "event_id": "evt_booking_requested_001",
  "occurred_at": "2026-05-21T12:00:00Z",
  "data": {
    "booking_id": 1,
    "user_id": 1,
    "equipment_id": 10,
    "start_time": "2026-05-22T10:00:00Z",
    "end_time": "2026-05-22T12:00:00Z",
    "status": "pending",
    "purpose": "PCR experiment"
  }
}
```

### BookingApproved

```json
{
  "event_type": "BookingApproved",
  "event_id": "evt_booking_approved_001",
  "occurred_at": "2026-05-21T12:15:00Z",
  "data": {
    "booking_id": 1,
    "user_id": 1,
    "equipment_id": 10,
    "start_time": "2026-05-22T10:00:00Z",
    "end_time": "2026-05-22T12:00:00Z",
    "status": "approved",
    "admin_comment": "Approved for scheduled lab use."
  }
}
```

### NotificationRequested

```json
{
  "event_type": "NotificationRequested",
  "event_id": "evt_notification_requested_001",
  "occurred_at": "2026-05-21T12:16:00Z",
  "data": {
    "user_id": 1,
    "booking_id": 1,
    "type": "booking_approved",
    "recipient_email": "ada@example.com",
    "subject": "Booking approved",
    "body": "Your lab equipment booking has been approved."
  }
}
```

## 6. Producer And Consumer Plan

The planned producer and consumer responsibilities are:

- User Service produces `UserRegistered`.
- Equipment Service produces equipment events such as `EquipmentCreated`, `EquipmentUpdated`, and `EquipmentStatusChanged`.
- Booking Service produces booking events such as `BookingRequested`, `BookingApproved`, `BookingRejected`, `BookingCanceled`, and `BookingCompleted`.
- Notification Service consumes booking events and creates notification records.
- Notification Service may also produce `NotificationSent` and `NotificationFailed`.
- AI Assistant Service may consume `AIRecommendationRequested` in the future.

This approach allows each service to focus on its own business responsibility while still communicating important state changes to the rest of the system.

## 7. Current MVP Status

Kafka is not implemented in the current MVP.

The current system uses direct API calls and local service endpoints. Kafka is documented here as a future architectural improvement that can be added after the core MVP is stable.

## 8. Future Implementation Steps

Planned implementation steps:

1. Add Kafka and Zookeeper or Redpanda to `docker-compose.yml`.
2. Add Kafka client dependencies to the relevant services.
3. Create an event producer utility.
4. Create an event consumer utility.
5. Publish booking events from Booking Service.
6. Consume booking events in Notification Service.
7. Add retry and error handling.
8. Add event logging.

## 9. Risks

Introducing Kafka adds several risks:

- Added operational complexity.
- More difficult local debugging.
- More moving parts during demo.
- Requires careful schema and version management.

Because of these risks, Kafka should be introduced after the MVP endpoints and documentation are stable.
