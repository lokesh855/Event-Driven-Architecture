# Architecture Overview

This system implements a resilient, scalable, event-driven architecture for logging user activity events using Flask, RabbitMQ, and MySQL.

## High-Level Flow

1.  **Client** → `POST /api/v1/activity-events`
2.  **API Service** → Validates with **Pydantic**, then publishes to **Topic Exchange** asynchronously.
3.  **RabbitMQ** → Routes message based on `activity.event_type` to durable queues.
4.  **Consumer Service** → Processes events with **Retry Logic** and **Dead-Letter Queue (DLQ)** support.
5.  **MySQL** → Persists activity logs with **Idempotent Writes**.

---

## Core Components

### 1. API Service (Flask)
- **Validation**: Uses Pydantic (`ActivityEvent`) for strict schema enforcement (UUIDs, timestamps, IP addresses).
- **Async Publishing**: Offloads RabbitMQ interaction to background threads to ensure sub-second API response times.
- **Health Monitoring**: `/health` endpoint monitors both internal status and RabbitMQ connectivity.

### 2. Message Broker (RabbitMQ)
- **Topic Exchange**: `activity_events_exchange` allows flexible routing based on event types (e.g., `activity.user.login`, `activity.system.error`).
- **Resilience**:
    - **Durable Queues**: Ensures messages survive broker restarts.
    - **Dead-Letter Exchange (DLX)**: Automatically routes persistently failing messages to a dedicated DLQ.
    - **Acknowledge Pattern**: Messages are only acknowledged (*ack*) after successful database persistence.

### 3. Consumer Service (Python Worker)
- **Retry Mechanism**: Automatically retries failed processing up to 3 times (configurable via `RABBITMQ_RETRY_LIMIT`).
- **Error Handling**: Uses structured logging to provide clear visibility into failure modes.

### 4. Database (MySQL)
- **Schema**: Optimized with indexes on `user_id`, `event_type`, and `timestamp`.
- **Idempotency**: Uses `INSERT IGNORE` to prevent duplicate processing from causing database errors or double entries.

---

## Failure Handling Strategy

| Scenario | Strategy |
| :--- | :--- |
| **API cannot reach RabbitMQ** | Returns `500 Internal Server Error` with detailed health status. |
| **Transient Database Failure** | Consumer retries processing up to N times. |
| **Malformed/Persistent Failure** | Message routed to `activity_events_dlq` for manual inspection. |
| **Broker Restart** | Durable queues and persistent messages (`delivery_mode=2`) ensure no data loss. |

---

## Scalability & Monitoring
- **Horizontal Scaling**: Multiple instances of the Consumer can be deployed to handle high event volumes.
- **Structured Logging**: All components output JSON-formatted logs for easy ingestion into ELK/Splunk.
