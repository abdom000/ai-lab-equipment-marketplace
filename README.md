# AI-Powered Lab Equipment Booking Marketplace

A microservices backend for browsing lab equipment, reserving time slots, receiving AI-powered assistance, and tracking notifications — built with FastAPI, PostgreSQL, Kafka, and Docker.

## Architecture

```
┌──────────────┐
│  Frontend    │  port 8501 — FastAPI + Jinja2 demo UI
│  (Jinja2)    │
└──────┬───────┘
       │ HTTP
┌──────▼───────┐
│  API Gateway  │  port 8000 — routes /api/* to internal services
│  (FastAPI)    │
└──┬──┬──┬──┬──┘
   │  │  │  │
   ▼  ▼  ▼  ▼
┌──┐ ┌──┐ ┌──┐ ┌──┐
│U │ │E │ │B │ │N │
│se│ │qu│ │ok│ │ot│
│r │ │ip│ │in│ │if│
│  │ │  │ │g │ │y │
│Sv│ │Sv│ │Sv│ │Sv│
│c │ │c │ │c │ │c │
└┬─┘ └┬─┘ └┬─┘ └┬─┘
 │    │    │    │
 ▼    ▼    ▼    ▼
┌──┐ ┌──┐ ┌──┐ ┌──┐
│PG│ │PG│ │PG│ │PG│   PostgreSQL 16
└──┘ └──┘ └──┘ └──┘

        ┌─────────┐
        │  Kafka  │   booking-events topic
        └─────────┘

┌──────────────────┐
│  AI Assistant    │   Markdown KB + Ollama (optional)
└──────────────────┘
```

## Services

- **API Gateway** — routes `/api/*` requests to internal services
- **User Service** — registration, login, JWT auth, profile
- **Equipment Service** — equipment CRUD, search, filters
- **Booking Service** — booking requests, conflict detection, admin workflow, Kafka events
- **AI Assistant Service** — keyword RAG over Markdown KB, optional Ollama LLM
- **Notification Service** — notification records, status tracking
- **Frontend** — FastAPI + Jinja2 demo web UI

## Highlights

- **6 microservices** — independently deployable, each with its own database and Dockerfile
- **Event-driven design** — booking events published to Apache Kafka with graceful degradation
- **AI-powered assistant** — keyword RAG over a Markdown knowledge base with optional Ollama integration for LLM responses
- **JWT authentication** — bcrypt password hashing, token-based profile access
- **Admin booking workflow** — approve, reject, complete, cancel with time conflict detection
- **Demo frontend** — FastAPI + Jinja2 UI exercising all endpoints through the gateway
- **Fully containerized** — single `docker compose up --build` starts the entire stack

## Stack

Python, FastAPI, PostgreSQL, SQLAlchemy, Kafka, Docker, JWT, Jinja2, Ollama.

## Docs

| Document | Contents |
|----------|----------|
| [Architecture](./docs/architecture.md) | System context, container, and sequence diagrams |
| [API Docs](./docs/api-docs.md) | Complete API reference with curl examples |
| [Requirements](./docs/requirements.md) | Functional and non-functional requirements |
| [Event-Driven Design](./docs/event-driven-design.md) | Kafka topics, payloads, and producer/consumer plan |
| [Testing Plan](./docs/testing-plan.md) | Manual and automated testing strategy |

## Quick Start

```bash
docker compose up --build
```

Gateway: `http://localhost:8000` · Frontend: `http://localhost:8501`

## Notes

No real email delivery, Kafka consumers, database migrations, RBAC, or Redis yet. Chat history is in-memory only. See `docs/` for detailed documentation and known limitations.
