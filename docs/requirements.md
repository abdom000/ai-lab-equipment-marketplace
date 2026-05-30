# AI-Powered Lab Equipment Booking Marketplace Requirements

## 1. Project Title

AI-Powered Lab Equipment Booking Marketplace

## 2. Project Goal

The goal of this project is to provide a microservices-based backend system for a university lab equipment marketplace. The system allows students and researchers to browse lab equipment, request booking time slots, receive basic AI assistance from a local knowledge base, and log notification records related to booking activity.

The MVP focuses on core backend functionality using FastAPI services, PostgreSQL databases, and an API Gateway for request routing.

## 3. System Actors

### Student

A student can register, log in, view available lab equipment, create booking requests, cancel eligible bookings, and ask the AI assistant basic questions about the platform.

### Researcher

A researcher can use the same core functionality as a student, with the goal of booking lab equipment for research activities and experiments.

### Lab Admin

A lab admin manages lab operations. In the MVP, admin workflows include approving, rejecting, completing, and canceling bookings. Future versions should enforce admin-only access through role-based authorization.

## 4. Functional Requirements

### User Service

- The system shall allow users to register with full name, email, password, and role.
- The system shall prevent duplicate user registration by email.
- The system shall securely hash user passwords before storage.
- The system shall allow users to log in with email and password.
- The system shall issue JWT access tokens after successful login.
- The system shall provide a current user profile endpoint using a Bearer token.
- The system shall support the roles `student`, `researcher`, and `lab_admin`.

### Equipment Service

- The system shall allow equipment records to be created.
- The system shall allow equipment records to be listed with pagination.
- The system shall allow equipment records to be retrieved by id.
- The system shall allow equipment records to be updated.
- The system shall allow equipment records to be deleted.
- The system shall support searching equipment by name or description.
- The system shall support filtering equipment by category and status.
- The system shall support equipment statuses `available`, `unavailable`, and `under_maintenance`.

### Booking Service

- The system shall allow users to create booking requests using `user_id`, `equipment_id`, `start_time`, and `end_time`.
- The system shall validate that booking start time is before booking end time.
- The system shall detect conflicts for overlapping bookings for the same equipment.
- The system shall consider `pending` and `approved` bookings as blocking conflicts for new booking requests.
- The system shall allow bookings to be listed with optional filters.
- The system shall allow bookings to be retrieved by id.
- The system shall allow pending or approved bookings to be canceled.
- The system shall allow pending bookings to be approved.
- The system shall re-check conflicts with approved bookings before approval.
- The system shall allow pending bookings to be rejected.
- The system shall allow approved bookings to be marked as completed.
- The system shall support booking statuses `pending`, `approved`, `rejected`, `completed`, and `canceled`.

### Notification Service

- The system shall allow notification records to be created.
- The system shall store notification user id, optional booking id, type, recipient email, subject, body, status, and timestamps.
- The system shall allow notification records to be retrieved by id.
- The system shall allow notification records to be listed by user id.
- The system shall allow notification status to be updated.
- The system shall set `sent_at` when a notification is marked as `sent`.
- The system shall support notification statuses `pending`, `sent`, and `failed`.

### AI Assistant Service

- The system shall provide a chat endpoint for user questions.
- The system shall read local Markdown files from the knowledge base.
- The system shall search knowledge files using simple keyword matching.
- The system shall return source filenames used to generate a response.
- The system shall store chat history in memory during runtime.
- The system shall allow chat history to be listed.
- The system shall allow a single chat history item to be retrieved by id.

### API Gateway

- The system shall expose a single gateway entry point for client requests.
- The system shall route `/api/auth/*` and `/api/users/*` requests to the User Service.
- The system shall route `/api/equipment/*` requests to the Equipment Service.
- The system shall route `/api/bookings/*` requests to the Booking Service.
- The system shall route `/api/admin/bookings/*` requests to the Booking Service admin workflow.
- The system shall route `/api/ai/*` requests to the AI Assistant Service.
- The system shall route `/api/notifications/*` requests to the Notification Service.
- The system shall forward query parameters, JSON request bodies, `Authorization` headers, and `Content-Type` headers.
- The system shall return a clear error response when a downstream service is unreachable.

## 5. Non-Functional Requirements

### Scalability

The system shall be organized as independent services so that each service can be scaled separately in future deployments.

### Maintainability

The system shall use a clear project structure with separate modules for routes, schemas, models, database access, and service logic.

### Reliability

The system shall provide health endpoints for services and database connectivity checks where databases are used.

### Security

The system shall hash user passwords and use JWT access tokens for authenticated user profile access. Future versions should enforce role-based access control at the gateway and service levels.

### Performance

The system shall support basic pagination for list endpoints to avoid returning unbounded data.

### Portability

The system shall run with Docker Compose, making it portable across development environments that support Docker.

### Observability

The MVP shall expose health check endpoints. Future versions should add structured logging, metrics, tracing, and monitoring dashboards.

## 6. User Stories

### Student And Researcher Stories

- As a student, I want to register an account so that I can use the marketplace.
- As a researcher, I want to log in so that I can access my profile.
- As a student, I want to browse lab equipment so that I can find tools needed for experiments.
- As a researcher, I want to search equipment by keyword so that I can quickly find relevant devices.
- As a student, I want to create a booking request so that I can reserve equipment for a time slot.
- As a researcher, I want the system to detect booking conflicts so that double-booking is avoided.
- As a student, I want to cancel a pending or approved booking when I no longer need it.
- As a user, I want to ask the AI assistant basic questions so that I can understand booking rules and equipment statuses.

### Lab Admin Stories

- As a lab admin, I want to review pending bookings so that I can manage equipment usage.
- As a lab admin, I want to approve a valid booking so that a user can reserve equipment.
- As a lab admin, I want the system to re-check conflicts before approval so that approved bookings do not overlap.
- As a lab admin, I want to reject unsuitable booking requests with a comment.
- As a lab admin, I want to mark approved bookings as completed after the equipment has been used.
- As a lab admin, I want notification records to be logged so that booking-related communication can be tracked.

## 7. Main Use Cases

### Register User

A user submits registration details. The User Service validates the email, hashes the password, creates the user record, and returns the public user profile.

### Login User

A user submits email and password. The User Service verifies the credentials and returns a JWT access token.

### Browse Equipment

A user requests equipment records. The Equipment Service returns a paginated list and can apply category or status filters.

### Create Booking

A user submits a booking request with user id, equipment id, start time, end time, and optional purpose. The Booking Service validates the time range and creates a pending booking if no conflict exists.

### Detect Booking Conflict

The Booking Service checks whether the requested booking overlaps with existing pending or approved bookings for the same equipment.

### Approve Booking

A lab admin approves a pending booking. The Booking Service re-checks against approved bookings and sets the status to `approved` if no conflict exists.

### Reject Booking

A lab admin rejects a pending booking and may include an admin comment. The Booking Service sets the booking status to `rejected`.

### Complete Booking

A lab admin marks an approved booking as completed. The Booking Service sets the booking status to `completed`.

### Cancel Booking

A booking is canceled if its current status is pending or approved. The Booking Service sets the booking status to `canceled`.

### Ask AI Assistant

A user sends a message to the AI Assistant Service. The service searches local Markdown knowledge files and returns a structured mock response with source filenames.

### Create Notification Record

A notification request is submitted to the Notification Service. The service creates a notification record with `pending` status without sending a real email.

## 8. MVP Scope

The current MVP already implements:

- FastAPI microservice scaffold for all services.
- Docker Compose configuration for services and PostgreSQL databases.
- User registration, login, JWT token creation, and current user profile.
- Equipment create, read, update, delete, search, and filtering.
- Booking creation, conflict detection, listing, retrieval, cancellation, approval, rejection, and completion.
- Notification record creation, retrieval, user-based listing, and status updates.
- AI assistant chat using local Markdown files, source tracking, and in-memory history.
- API Gateway routing through `/api/*` to the appropriate internal services.
- Health checks for all services and database health checks for database-backed services.

## 9. Current Limitations

- No real email sending.
- AI assistant is a knowledge-base mock and is not connected to Ollama or OpenAI.
- No Kafka yet.
- No Redis yet.
- No Alembic migrations yet.
- Gateway does not enforce role-based permissions yet.

## 10. Future Improvements

- Add real email sending for notifications.
- Integrate Ollama or another LLM provider for AI responses.
- Add Redis caching for frequently accessed data.
- Add Kafka events for asynchronous communication between services.
- Add Alembic migrations for database schema management.
- Enforce roles and permissions through the API Gateway and service-level checks.
- Add automated unit, integration, and end-to-end tests.
- Add observability tools such as structured logging, metrics, tracing, and dashboards.
