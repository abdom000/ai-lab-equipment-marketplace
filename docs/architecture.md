# AI-Powered Lab Equipment Booking Marketplace Architecture

## 1. Project Architecture Overview

The current MVP uses a FastAPI microservices architecture. Each service is a separate FastAPI application with a focused responsibility, its own source code structure, and its own runtime container.

The API Gateway is the single external entry point for client applications. External clients send requests to the gateway using `/api/*` routes, and the gateway forwards those requests to the correct internal service.

The main services are separated by business capability:

- User Service manages users, login, JWT tokens, and current user profile.
- Equipment Service manages lab equipment records.
- Booking Service manages booking requests, conflict detection, and admin booking workflow.
- Notification Service stores notification records.
- AI Assistant Service answers basic questions from local Markdown knowledge files.
- API Gateway routes external traffic to the correct internal service.

This architecture keeps responsibilities clear and allows services to evolve independently as the project grows.

## 2. Architecture Goals

### Separation Of Concerns

Each service owns a specific part of the business domain. This keeps code easier to understand and reduces coupling between unrelated features.

### Independent Service Development

Services can be developed, tested, and deployed independently. For example, equipment search can evolve without changing user registration logic.

### Scalability

The architecture allows individual services to be scaled based on demand. For example, the API Gateway or Equipment Service could be scaled separately from the Notification Service.

### Maintainability

Each service follows a consistent structure with modules for API routes, schemas, models, database access, and service logic.

### Testability

Service boundaries make it possible to test each service independently. Future integration tests can also verify gateway routing and cross-service workflows.

### Future Extensibility

The architecture is prepared for future additions such as Kafka events, Redis caching, Alembic migrations, real email delivery, role enforcement, and LLM integration.

## 3. Services

### API Gateway

**Responsibility:**  
The API Gateway exposes a single external API and forwards requests to internal services.

**Main endpoints:**

- `GET /health`
- `/api/auth/*`
- `/api/users/*`
- `/api/equipment/*`
- `/api/bookings/*`
- `/api/admin/bookings/*`
- `/api/ai/*`
- `/api/notifications/*`

**Data ownership:**  
The API Gateway does not own persistent business data.

**Current MVP implementation status:**  
Implemented as a simple HTTP forwarding layer using `httpx`. It forwards JSON bodies, query parameters, `Authorization`, and `Content-Type` headers. It does not enforce authentication or role-based permissions yet.

### User Service

**Responsibility:**  
The User Service manages user registration, login, JWT token creation, and current user profile retrieval.

**Main endpoints:**

- `GET /health`
- `GET /health/db`
- `POST /auth/register`
- `POST /auth/login`
- `GET /users/me`

**Data ownership:**  
The User Service owns user records in `user-db`.

**Current MVP implementation status:**  
Registration, login, password hashing, JWT generation, and current user profile are implemented.

### Equipment Service

**Responsibility:**  
The Equipment Service manages lab equipment records and supports catalog browsing.

**Main endpoints:**

- `GET /health`
- `GET /health/db`
- `POST /equipment`
- `GET /equipment`
- `GET /equipment/{equipment_id}`
- `PATCH /equipment/{equipment_id}`
- `DELETE /equipment/{equipment_id}`
- `GET /equipment/search`

**Data ownership:**  
The Equipment Service owns equipment records in `equipment-db`.

**Current MVP implementation status:**  
Equipment create, list, get by id, update, delete, search, and category/status filtering are implemented.

### Booking Service

**Responsibility:**  
The Booking Service manages equipment booking requests, time conflict detection, cancellation, and admin workflow.

**Main endpoints:**

- `GET /health`
- `GET /health/db`
- `POST /bookings`
- `GET /bookings`
- `GET /bookings/{booking_id}`
- `PATCH /bookings/{booking_id}/cancel`
- `PATCH /admin/bookings/{booking_id}/approve`
- `PATCH /admin/bookings/{booking_id}/reject`
- `PATCH /admin/bookings/{booking_id}/complete`

**Data ownership:**  
The Booking Service owns booking records in `booking-db`.

**Current MVP implementation status:**  
Booking creation, conflict detection, listing, retrieval, cancellation, approval, rejection, and completion are implemented. The service stores `user_id` and `equipment_id` as integers and does not call User Service or Equipment Service yet.

### Notification Service

**Responsibility:**  
The Notification Service logs notification records related to platform activity.

**Main endpoints:**

- `GET /health`
- `GET /health/db`
- `POST /notifications/send`
- `GET /notifications/{notification_id}`
- `GET /notifications/user/{user_id}`
- `PATCH /notifications/{notification_id}/status`

**Data ownership:**  
The Notification Service owns notification records in `notification-db`.

**Current MVP implementation status:**  
Notification logging, retrieval, user-based listing, and status updates are implemented. The service does not send real emails yet.

### AI Assistant Service

**Responsibility:**  
The AI Assistant Service provides a basic chat endpoint that answers questions using local project knowledge files.

**Main endpoints:**

- `GET /health`
- `POST /ai/chat`
- `GET /ai/history`
- `GET /ai/history/{conversation_id}`

**Data ownership:**  
The AI Assistant Service currently does not own a database. It reads Markdown files from `knowledge_base` and stores chat history in memory.

**Current MVP implementation status:**  
Implemented as a knowledge-base mock. It searches local Markdown files, returns source filenames, and stores chat history in a module-level list.

## 4. Database Architecture

The MVP uses separate PostgreSQL databases for services that persist business data:

- `user-db`: stores user records.
- `equipment-db`: stores equipment records.
- `booking-db`: stores booking records.
- `notification-db`: stores notification records.

Each service owns its own data to maintain clear service boundaries. This design prevents unrelated services from directly modifying each other's data and supports independent development, scaling, and future deployment.

The AI Assistant Service currently does not use a database. It reads Markdown files from the root `knowledge_base` directory and stores chat history in memory. This is acceptable for the MVP but should be replaced with persistent storage in a future version if chat history must survive restarts.

## 5. API Gateway Routing

The API Gateway maps external `/api/*` routes to internal service routes:

| Gateway route | Internal service |
| --- | --- |
| `/api/auth/*` | `user-service` |
| `/api/users/*` | `user-service` |
| `/api/equipment/*` | `equipment-service` |
| `/api/bookings/*` | `booking-service` |
| `/api/admin/bookings/*` | `booking-service` |
| `/api/ai/*` | `ai-assistant-service` |
| `/api/notifications/*` | `notification-service` |

The gateway currently forwards common HTTP methods: `GET`, `POST`, `PATCH`, and `DELETE`.

## 6. Booking Workflow

Booking records use the following statuses:

- `pending`: booking request has been created and awaits admin decision.
- `approved`: booking has been approved by a lab admin.
- `rejected`: booking has been rejected by a lab admin.
- `completed`: approved booking has been completed.
- `canceled`: booking has been canceled.

Conflict detection is based on overlapping time ranges for the same equipment. A conflict exists when:

```text
new_start < existing_end AND new_end > existing_start
```

For new booking requests, the Booking Service checks against existing `pending` and `approved` bookings. Before approving a booking, the service re-checks conflicts against other `approved` bookings and excludes the current booking itself.

## 7. AI Assistant Architecture

The current AI Assistant Service is a knowledge-base mock implementation. It does not call Ollama, OpenAI, or any external LLM provider.

Current behavior:

- Reads Markdown files from `knowledge_base`.
- Searches for keywords from the user message inside file content.
- Returns a structured response based on matched context.
- Returns source filenames used for the response.
- Stores chat history in memory.

Future versions can integrate Ollama for local LLM responses. In that design, the Markdown search result can be used as retrieved context, and the LLM can generate a more natural answer.

## 8. Notification Architecture

The Notification Service currently stores notification records only. It does not send real emails.

Notification statuses:

- `pending`: notification record has been created.
- `sent`: notification has been marked as sent.
- `failed`: notification has been marked as failed.

Future versions should add real email delivery and event-driven triggers. For example, when a booking is approved, the Booking Service can publish an event and the Notification Service can consume it to create and send an email notification.

## 9. Future Event-Driven Architecture

Kafka is planned for asynchronous communication between services. Instead of services calling each other directly for every workflow, services can publish and consume events.

Planned events include:

- `BookingRequested`
- `BookingApproved`
- `BookingRejected`
- `BookingCanceled`
- `NotificationRequested`
- `AIRecommendationRequested`

This approach would reduce tight coupling and make workflows more resilient and extensible.

## 10. Future Redis Caching

Redis is planned for caching frequently accessed data and reducing database load.

Planned Redis use cases include:

- Equipment catalog cache.
- Equipment details cache.
- Availability checks.

Redis could also support rate limiting, temporary tokens, and short-lived workflow state in later versions.

## 11. Security Architecture

Current security features:

- User passwords are hashed using bcrypt through Passlib.
- Login returns JWT access tokens.
- `GET /users/me` requires a Bearer token in the User Service.

Current limitations:

- The API Gateway forwards `Authorization` headers but does not enforce authentication.
- Role-based permissions are not enforced yet.
- Admin endpoints are not protected yet.

Future versions should enforce role-based access through the API Gateway and service-level checks. For example, only users with the `lab_admin` role should be allowed to approve, reject, or complete bookings.

## 12. Observability Plan

The MVP currently relies on basic service logs and health check endpoints.

Future observability tools may include:

- Prometheus for metrics collection.
- Grafana for dashboards.
- Loki for centralized logs.
- OpenTelemetry for distributed tracing.

These tools would help monitor service health, request latency, error rates, and cross-service workflows.

## 13. Current Architecture Limitations

- No Kafka yet.
- No Redis yet.
- No Alembic yet.
- No real email sending.
- Gateway does not enforce role permissions yet.
- AI assistant is not connected to an LLM yet.

## 14. Mermaid Diagrams

### System Context Diagram

```mermaid
flowchart LR
    Student[Student]
    Researcher[Researcher]
    Admin[Lab Admin]
    Gateway[API Gateway]
    System[AI-Powered Lab Equipment Booking Marketplace]

    Student --> Gateway
    Researcher --> Gateway
    Admin --> Gateway
    Gateway --> System
```

### Container Diagram

```mermaid
flowchart TB
    Client[Client Application]
    Gateway[API Gateway\nFastAPI]

    User[User Service\nFastAPI]
    Equipment[Equipment Service\nFastAPI]
    Booking[Booking Service\nFastAPI]
    Notification[Notification Service\nFastAPI]
    AI[AI Assistant Service\nFastAPI]

    UserDB[(user-db)]
    EquipmentDB[(equipment-db)]
    BookingDB[(booking-db)]
    NotificationDB[(notification-db)]
    KB[(Markdown Knowledge Base)]

    Client --> Gateway
    Gateway --> User
    Gateway --> Equipment
    Gateway --> Booking
    Gateway --> Notification
    Gateway --> AI

    User --> UserDB
    Equipment --> EquipmentDB
    Booking --> BookingDB
    Notification --> NotificationDB
    AI --> KB
```

### Booking Sequence Diagram

```mermaid
sequenceDiagram
    participant Client
    participant Gateway as API Gateway
    participant Booking as Booking Service
    participant DB as booking-db

    Client->>Gateway: POST /api/bookings
    Gateway->>Booking: POST /bookings
    Booking->>Booking: Validate start_time < end_time
    Booking->>DB: Check overlapping pending/approved bookings
    alt Conflict exists
        Booking-->>Gateway: 409 Conflict
        Gateway-->>Client: 409 Conflict
    else No conflict
        Booking->>DB: Create pending booking
        DB-->>Booking: Booking record
        Booking-->>Gateway: 201 BookingRead
        Gateway-->>Client: 201 BookingRead
    end
```

### AI Assistant Sequence Diagram

```mermaid
sequenceDiagram
    participant Client
    participant Gateway as API Gateway
    participant AI as AI Assistant Service
    participant KB as Markdown Knowledge Base
    participant History as In-Memory History

    Client->>Gateway: POST /api/ai/chat
    Gateway->>AI: POST /ai/chat
    AI->>KB: Load and search Markdown files
    KB-->>AI: Matched context and sources
    AI->>AI: Generate mock response
    AI->>History: Store chat item
    AI-->>Gateway: ChatResponse
    Gateway-->>Client: ChatResponse
```
