# AI-Powered Lab Equipment Booking Marketplace API Documentation

## 1. Overview

The public API base URL for the current MVP is:

```text
http://localhost:8000
```

External clients should use the API Gateway for all application requests. The gateway exposes routes under `/api/*` and forwards them to the correct internal service.

Internal services are also available on ports `8001` through `8005` for development and testing only:

- User Service: `http://localhost:8001`
- Equipment Service: `http://localhost:8002`
- Booking Service: `http://localhost:8003`
- AI Assistant Service: `http://localhost:8004`
- Notification Service: `http://localhost:8005`

## 2. Health Checks

### API Gateway Health

```http
GET /health
```

Example:

```bash
curl http://localhost:8000/health
```

Response:

```json
{
  "status": "ok",
  "service": "api-gateway"
}
```

### Internal Service Health URLs

```text
http://localhost:8001/health
http://localhost:8002/health
http://localhost:8003/health
http://localhost:8004/health
http://localhost:8005/health
```

Database health checks for database-backed services:

```text
http://localhost:8001/health/db
http://localhost:8002/health/db
http://localhost:8003/health/db
http://localhost:8005/health/db
```

## 3. Authentication API

### Register User

```http
POST /api/auth/register
```

Request:

```bash
curl -X POST http://localhost:8000/api/auth/register \
  -H "Content-Type: application/json" \
  -d '{
    "full_name": "Ada Lovelace",
    "email": "ada@example.com",
    "password": "strong-password",
    "role": "researcher"
  }'
```

Response:

```json
{
  "id": 1,
  "full_name": "Ada Lovelace",
  "email": "ada@example.com",
  "role": "researcher",
  "created_at": "2026-05-21T10:00:00Z",
  "updated_at": "2026-05-21T10:00:00Z"
}
```

### Login User

```http
POST /api/auth/login
```

Request:

```bash
curl -X POST http://localhost:8000/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{
    "email": "ada@example.com",
    "password": "strong-password"
  }'
```

Response:

```json
{
  "access_token": "<jwt_access_token>",
  "token_type": "bearer"
}
```

### Get Current User

```http
GET /api/users/me
```

Request:

```bash
curl http://localhost:8000/api/users/me \
  -H "Authorization: Bearer <jwt_access_token>"
```

Response:

```json
{
  "id": 1,
  "full_name": "Ada Lovelace",
  "email": "ada@example.com",
  "role": "researcher",
  "created_at": "2026-05-21T10:00:00Z",
  "updated_at": "2026-05-21T10:00:00Z"
}
```

## 4. Equipment API

### Create Equipment

```http
POST /api/equipment
```

Request:

```bash
curl -X POST http://localhost:8000/api/equipment \
  -H "Content-Type: application/json" \
  -d '{
    "name": "PCR Machine",
    "category": "Molecular Biology",
    "description": "Thermal cycler for PCR amplification.",
    "image_url": "https://example.com/pcr-machine.jpg",
    "status": "available",
    "location": "Lab A",
    "usage_rules": "Book at least 24 hours in advance."
  }'
```

Response:

```json
{
  "id": 1,
  "name": "PCR Machine",
  "category": "Molecular Biology",
  "description": "Thermal cycler for PCR amplification.",
  "image_url": "https://example.com/pcr-machine.jpg",
  "status": "available",
  "location": "Lab A",
  "usage_rules": "Book at least 24 hours in advance.",
  "created_at": "2026-05-21T10:10:00Z",
  "updated_at": "2026-05-21T10:10:00Z"
}
```

### List Equipment

```http
GET /api/equipment
```

Request:

```bash
curl "http://localhost:8000/api/equipment?limit=50&offset=0"
```

Response:

```json
[
  {
    "id": 1,
    "name": "PCR Machine",
    "category": "Molecular Biology",
    "description": "Thermal cycler for PCR amplification.",
    "image_url": "https://example.com/pcr-machine.jpg",
    "status": "available",
    "location": "Lab A",
    "usage_rules": "Book at least 24 hours in advance.",
    "created_at": "2026-05-21T10:10:00Z",
    "updated_at": "2026-05-21T10:10:00Z"
  }
]
```

### Get Equipment By ID

```http
GET /api/equipment/{equipment_id}
```

Request:

```bash
curl http://localhost:8000/api/equipment/1
```

Response:

```json
{
  "id": 1,
  "name": "PCR Machine",
  "category": "Molecular Biology",
  "description": "Thermal cycler for PCR amplification.",
  "image_url": "https://example.com/pcr-machine.jpg",
  "status": "available",
  "location": "Lab A",
  "usage_rules": "Book at least 24 hours in advance.",
  "created_at": "2026-05-21T10:10:00Z",
  "updated_at": "2026-05-21T10:10:00Z"
}
```

### Update Equipment

```http
PATCH /api/equipment/{equipment_id}
```

Request:

```bash
curl -X PATCH http://localhost:8000/api/equipment/1 \
  -H "Content-Type: application/json" \
  -d '{
    "status": "under_maintenance",
    "location": "Lab B"
  }'
```

Response:

```json
{
  "id": 1,
  "name": "PCR Machine",
  "category": "Molecular Biology",
  "description": "Thermal cycler for PCR amplification.",
  "image_url": "https://example.com/pcr-machine.jpg",
  "status": "under_maintenance",
  "location": "Lab B",
  "usage_rules": "Book at least 24 hours in advance.",
  "created_at": "2026-05-21T10:10:00Z",
  "updated_at": "2026-05-21T10:20:00Z"
}
```

### Delete Equipment

```http
DELETE /api/equipment/{equipment_id}
```

Request:

```bash
curl -X DELETE http://localhost:8000/api/equipment/1
```

Response:

```json
{
  "status": "deleted",
  "id": 1
}
```

### Search Equipment

```http
GET /api/equipment/search?q=...
```

Request:

```bash
curl "http://localhost:8000/api/equipment/search?q=PCR"
```

Response:

```json
[
  {
    "id": 1,
    "name": "PCR Machine",
    "category": "Molecular Biology",
    "description": "Thermal cycler for PCR amplification.",
    "image_url": "https://example.com/pcr-machine.jpg",
    "status": "available",
    "location": "Lab A",
    "usage_rules": "Book at least 24 hours in advance.",
    "created_at": "2026-05-21T10:10:00Z",
    "updated_at": "2026-05-21T10:10:00Z"
  }
]
```

### Filter Equipment

```http
GET /api/equipment?category=...&status=...
```

Request:

```bash
curl "http://localhost:8000/api/equipment?category=Molecular%20Biology&status=available"
```

Response:

```json
[
  {
    "id": 1,
    "name": "PCR Machine",
    "category": "Molecular Biology",
    "description": "Thermal cycler for PCR amplification.",
    "image_url": "https://example.com/pcr-machine.jpg",
    "status": "available",
    "location": "Lab A",
    "usage_rules": "Book at least 24 hours in advance.",
    "created_at": "2026-05-21T10:10:00Z",
    "updated_at": "2026-05-21T10:10:00Z"
  }
]
```

## 5. Booking API

### Create Booking

```http
POST /api/bookings
```

Request:

```bash
curl -X POST http://localhost:8000/api/bookings \
  -H "Content-Type: application/json" \
  -d '{
    "user_id": 1,
    "equipment_id": 1,
    "start_time": "2026-05-22T10:00:00Z",
    "end_time": "2026-05-22T12:00:00Z",
    "purpose": "PCR experiment"
  }'
```

Response:

```json
{
  "id": 1,
  "user_id": 1,
  "equipment_id": 1,
  "start_time": "2026-05-22T10:00:00Z",
  "end_time": "2026-05-22T12:00:00Z",
  "status": "pending",
  "purpose": "PCR experiment",
  "admin_comment": null,
  "created_at": "2026-05-21T10:30:00Z",
  "updated_at": "2026-05-21T10:30:00Z"
}
```

Conflict response:

```http
HTTP/1.1 409 Conflict
```

```json
{
  "detail": "Equipment is already booked for the requested time range."
}
```

### List Bookings

```http
GET /api/bookings
```

Request:

```bash
curl "http://localhost:8000/api/bookings?user_id=1&equipment_id=1&status=pending&limit=50&offset=0"
```

Response:

```json
[
  {
    "id": 1,
    "user_id": 1,
    "equipment_id": 1,
    "start_time": "2026-05-22T10:00:00Z",
    "end_time": "2026-05-22T12:00:00Z",
    "status": "pending",
    "purpose": "PCR experiment",
    "admin_comment": null,
    "created_at": "2026-05-21T10:30:00Z",
    "updated_at": "2026-05-21T10:30:00Z"
  }
]
```

### Get Booking By ID

```http
GET /api/bookings/{booking_id}
```

Request:

```bash
curl http://localhost:8000/api/bookings/1
```

Response:

```json
{
  "id": 1,
  "user_id": 1,
  "equipment_id": 1,
  "start_time": "2026-05-22T10:00:00Z",
  "end_time": "2026-05-22T12:00:00Z",
  "status": "pending",
  "purpose": "PCR experiment",
  "admin_comment": null,
  "created_at": "2026-05-21T10:30:00Z",
  "updated_at": "2026-05-21T10:30:00Z"
}
```

### Cancel Booking

```http
PATCH /api/bookings/{booking_id}/cancel
```

Request:

```bash
curl -X PATCH http://localhost:8000/api/bookings/1/cancel \
  -H "Content-Type: application/json" \
  -d '{
    "admin_comment": "Canceled by request."
  }'
```

Response:

```json
{
  "id": 1,
  "user_id": 1,
  "equipment_id": 1,
  "start_time": "2026-05-22T10:00:00Z",
  "end_time": "2026-05-22T12:00:00Z",
  "status": "canceled",
  "purpose": "PCR experiment",
  "admin_comment": "Canceled by request.",
  "created_at": "2026-05-21T10:30:00Z",
  "updated_at": "2026-05-21T10:40:00Z"
}
```

## 6. Admin Booking API

### Approve Booking

```http
PATCH /api/admin/bookings/{booking_id}/approve
```

Request:

```bash
curl -X PATCH http://localhost:8000/api/admin/bookings/1/approve \
  -H "Content-Type: application/json" \
  -d '{
    "admin_comment": "Approved for scheduled lab use."
  }'
```

Response:

```json
{
  "id": 1,
  "user_id": 1,
  "equipment_id": 1,
  "start_time": "2026-05-22T10:00:00Z",
  "end_time": "2026-05-22T12:00:00Z",
  "status": "approved",
  "purpose": "PCR experiment",
  "admin_comment": "Approved for scheduled lab use.",
  "created_at": "2026-05-21T10:30:00Z",
  "updated_at": "2026-05-21T10:45:00Z"
}
```

### Reject Booking

```http
PATCH /api/admin/bookings/{booking_id}/reject
```

Request:

```bash
curl -X PATCH http://localhost:8000/api/admin/bookings/2/reject \
  -H "Content-Type: application/json" \
  -d '{
    "admin_comment": "Requested slot is not suitable."
  }'
```

Response:

```json
{
  "id": 2,
  "user_id": 1,
  "equipment_id": 1,
  "start_time": "2026-05-23T10:00:00Z",
  "end_time": "2026-05-23T12:00:00Z",
  "status": "rejected",
  "purpose": "PCR experiment",
  "admin_comment": "Requested slot is not suitable.",
  "created_at": "2026-05-21T10:30:00Z",
  "updated_at": "2026-05-21T10:45:00Z"
}
```

### Complete Booking

```http
PATCH /api/admin/bookings/{booking_id}/complete
```

Request:

```bash
curl -X PATCH http://localhost:8000/api/admin/bookings/1/complete \
  -H "Content-Type: application/json" \
  -d '{
    "admin_comment": "Equipment returned in good condition."
  }'
```

Response:

```json
{
  "id": 1,
  "user_id": 1,
  "equipment_id": 1,
  "start_time": "2026-05-22T10:00:00Z",
  "end_time": "2026-05-22T12:00:00Z",
  "status": "completed",
  "purpose": "PCR experiment",
  "admin_comment": "Equipment returned in good condition.",
  "created_at": "2026-05-21T10:30:00Z",
  "updated_at": "2026-05-21T13:00:00Z"
}
```

## 7. Notification API

### Create Notification

```http
POST /api/notifications/send
```

Request:

```bash
curl -X POST http://localhost:8000/api/notifications/send \
  -H "Content-Type: application/json" \
  -d '{
    "user_id": 1,
    "booking_id": 1,
    "type": "booking_created",
    "recipient_email": "ada@example.com",
    "subject": "Booking created",
    "body": "Your booking request has been logged."
  }'
```

Response:

```json
{
  "id": 1,
  "user_id": 1,
  "booking_id": 1,
  "type": "booking_created",
  "recipient_email": "ada@example.com",
  "subject": "Booking created",
  "body": "Your booking request has been logged.",
  "status": "pending",
  "created_at": "2026-05-21T11:00:00Z",
  "sent_at": null
}
```

### Get Notification By ID

```http
GET /api/notifications/{notification_id}
```

Request:

```bash
curl http://localhost:8000/api/notifications/1
```

Response:

```json
{
  "id": 1,
  "user_id": 1,
  "booking_id": 1,
  "type": "booking_created",
  "recipient_email": "ada@example.com",
  "subject": "Booking created",
  "body": "Your booking request has been logged.",
  "status": "pending",
  "created_at": "2026-05-21T11:00:00Z",
  "sent_at": null
}
```

### Get Notifications By User

```http
GET /api/notifications/user/{user_id}
```

Request:

```bash
curl "http://localhost:8000/api/notifications/user/1?limit=50&offset=0"
```

Response:

```json
[
  {
    "id": 1,
    "user_id": 1,
    "booking_id": 1,
    "type": "booking_created",
    "recipient_email": "ada@example.com",
    "subject": "Booking created",
    "body": "Your booking request has been logged.",
    "status": "pending",
    "created_at": "2026-05-21T11:00:00Z",
    "sent_at": null
  }
]
```

### Update Notification Status

```http
PATCH /api/notifications/{notification_id}/status
```

Request:

```bash
curl -X PATCH http://localhost:8000/api/notifications/1/status \
  -H "Content-Type: application/json" \
  -d '{
    "status": "sent"
  }'
```

Response:

```json
{
  "id": 1,
  "user_id": 1,
  "booking_id": 1,
  "type": "booking_created",
  "recipient_email": "ada@example.com",
  "subject": "Booking created",
  "body": "Your booking request has been logged.",
  "status": "sent",
  "created_at": "2026-05-21T11:00:00Z",
  "sent_at": "2026-05-21T11:05:00Z"
}
```

## 8. AI Assistant API

### Send Chat Message

```http
POST /api/ai/chat
```

Request:

```bash
curl -X POST http://localhost:8000/api/ai/chat \
  -H "Content-Type: application/json" \
  -d '{
    "user_id": 1,
    "message": "What are the booking rules?"
  }'
```

Response:

```json
{
  "response": "Based on the project knowledge base, here is the most relevant guidance...",
  "sources": [
    "booking_rules.md"
  ]
}
```

### Get Chat History

```http
GET /api/ai/history
```

Request:

```bash
curl http://localhost:8000/api/ai/history
```

Response:

```json
[
  {
    "id": 1,
    "user_id": 1,
    "user_message": "What are the booking rules?",
    "assistant_response": "Based on the project knowledge base, here is the most relevant guidance...",
    "sources": [
      "booking_rules.md"
    ],
    "created_at": "2026-05-21T11:10:00Z"
  }
]
```

### Get One Chat History Item

```http
GET /api/ai/history/{conversation_id}
```

Request:

```bash
curl http://localhost:8000/api/ai/history/1
```

Response:

```json
{
  "id": 1,
  "user_id": 1,
  "user_message": "What are the booking rules?",
  "assistant_response": "Based on the project knowledge base, here is the most relevant guidance...",
  "sources": [
    "booking_rules.md"
  ],
  "created_at": "2026-05-21T11:10:00Z"
}
```

## 9. Common Status Codes

| Status code | Meaning |
| ---: | --- |
| 200 OK | Request succeeded |
| 201 Created | Resource was created successfully |
| 400 Bad Request | Request is invalid for business rules |
| 401 Unauthorized | Authentication is missing, invalid, or expired |
| 404 Not Found | Requested resource does not exist |
| 409 Conflict | Request conflicts with existing state, such as overlapping booking times |
| 422 Validation Error | Request body or query parameters failed validation |
| 503 Service Unavailable | Downstream service is unreachable |
