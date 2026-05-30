# Testing Plan

## 1. Project Name

AI-Powered Lab Equipment Booking Marketplace

## 2. Testing Goals

The testing strategy for the current MVP aims to:

- Verify API correctness.
- Verify service health.
- Verify booking conflict detection.
- Verify authentication flow.
- Verify API Gateway routing.
- Verify notification logging.
- Verify AI assistant basic behavior.

## 3. Test Levels

### Manual API Tests With curl

Manual `curl` tests are currently the primary verification method for the MVP. They are used to confirm that services are reachable, endpoints return expected responses, and gateway routes forward requests correctly.

### Unit Tests For Service Logic

Unit tests should be added for isolated service logic such as password hashing, JWT token handling, booking conflict rules, AI knowledge search, and notification status updates.

### Integration Tests For API Endpoints

Integration tests should validate each service endpoint with a test database or test runtime. These tests should verify request validation, database persistence, status codes, and response bodies.

### Future End-To-End Tests Through The API Gateway

Future end-to-end tests should execute complete workflows through the API Gateway, such as registering a user, logging in, creating equipment, creating a booking, approving the booking, and logging a notification.

## 4. Current Manual Test Checklist

- Health checks for all services.
- User registration.
- Duplicate email validation.
- User login.
- Get current user with JWT.
- Equipment create, list, update, delete, search, and filter.
- Booking create.
- Booking conflict detection.
- Booking cancel.
- Admin approve, reject, and complete.
- Notification create, get, and update status.
- AI chat and history.
- API Gateway routing.

## 5. Suggested Automated Tests

### User Service

- Register user successfully.
- Reject duplicate email.
- Login successfully.
- Reject wrong password.
- Get current user with valid token.
- Reject invalid token.

### Equipment Service

- Create equipment.
- List equipment.
- Get equipment by id.
- Update equipment.
- Delete equipment.
- Search equipment.
- Filter equipment by status/category.

### Booking Service

- Create booking.
- Reject overlapping booking.
- Allow non-overlapping booking.
- Cancel booking.
- Approve booking.
- Reject booking.
- Complete booking.

### Notification Service

- Create notification.
- Get notification by id.
- Get notifications by user.
- Mark notification as sent.
- Mark notification as failed.

### AI Assistant Service

- Ask question.
- Return response.
- Return sources.
- Store history.
- Get history item.

### API Gateway

- Login through gateway.
- Route equipment requests.
- Route booking requests.
- Route AI requests.
- Route notification requests.

## 6. Future Improvements

- Add pytest setup for all services.
- Add test database containers.
- Add a CI pipeline.
- Add coverage reports.
- Add contract tests between services.
