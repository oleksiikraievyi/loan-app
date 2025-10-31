# Loan Application Service

A FastAPI-based microservice for processing loan applications with asynchronous event-driven architecture.

## Architecture Overview

This service implements a **CQRS (Command Query Responsibility Segregation)** pattern with event-driven architecture for handling loan applications. The system is designed for scalability, leveraging Kafka for asynchronous processing and Redis for caching.

### High-Level Architecture

```
┌─────────────┐
│   Client    │
└──────┬──────┘
       │
       ▼
┌─────────────────────────────────────────────────────────┐
│                    FastAPI Application                  │
├─────────────────────────────────────────────────────────┤
│  ┌──────────────┐         ┌──────────────────────────┐ │
│  │   Commands   │         │        Queries           │ │
│  │              │         │                          │ │
│  │ Create       │         │ Get Latest Application   │ │
│  │ Application  │         │ (with Redis cache)       │ │
│  └──────┬───────┘         └──────────────────────────┘ │
│         │                                               │
│         ▼                                               │
│  ┌─────────────┐                                       │
│  │   Kafka     │                                       │
│  │  Producer   │                                       │
│  └──────┬──────┘                                       │
└─────────┼─────────────────────────────────────────────┘
          │
          ▼
   ┌──────────────┐
   │    Kafka     │
   │    Topic     │
   │ application- │
   │  requests    │
   └──────┬───────┘
          │
          ▼
┌─────────────────────────────────────────────────────────┐
│           Background Worker (Kafka Consumer)            │
├─────────────────────────────────────────────────────────┤
│  ┌──────────────────────────────────────────────────┐  │
│  │  Process Application Request                     │  │
│  │  - Determine approval status based on threshold  │  │
│  │  - Save to PostgreSQL                            │  │
│  │  - Update Redis cache                            │  │
│  └──────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────┘
          │                            │
          ▼                            ▼
   ┌─────────────┐            ┌──────────────┐
   │ PostgreSQL  │            │    Redis     │
   │  (Persist)  │            │   (Cache)    │
   └─────────────┘            └──────────────┘
```

## Data Flow

### Creating an Application
1. Client sends POST request to `/applications/`
2. `CreateApplicationCommandHandler` generates unique ID
3. Application request published to Kafka topic (keyed by `applicant_id`)
4. API returns 204 immediately (fire-and-forget)
5. Background worker consumes message
6. `SaveApplicationCommandHandler` evaluates application
   - Amount ≤ $10,000 → APPROVED
   - Amount > $10,000 → REJECTED
7. Saved to PostgreSQL with status
8. Latest application cached in Redis (1-hour TTL)

### Retrieving an Application
1. Client sends GET request to `/applications/{applicant_id}`
2. `GetLatestApplicationQueryHandler` checks Redis cache
3. If cache hit → return immediately
4. If cache miss → query PostgreSQL
5. Update Redis cache with result
6. Return application data

## Running the Application

### Start Infrastructure Dependencies
```bash
make run-deps  # Starts PostgreSQL, Redis, Kafka via Docker Compose
```

### Run the Application
```bash
# Development mode (auto-reload)
make run-dev

# Production mode
make run-app
```

### Run Tests
```bash
make tests
```

### Stop Dependencies
```bash
make stop-deps
```

## API Examples

### Create Application
```bash
curl -X POST http://localhost:3000/applications/ \
  -H "Content-Type: application/json" \
  -d '{
    "applicant_id": "user123",
    "amount": 5000,
    "term_months": 12
  }'
```

### Get Latest Application
```bash
curl http://localhost:3000/applications/user123
```

Response:
```json
{
  "id": "user123-a1b2c3d4",
  "applicant_id": "user123",
  "amount": 5000,
  "term_months": 12,
  "status": "approved",
}
```
