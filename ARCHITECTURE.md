# Architecture

## Overview
This project is built using an **Event-Driven Architecture**.  
Services communicate with each other asynchronously using **RabbitMQ** instead of direct database calls.

---

## High-Level Flow

Client → API Service → RabbitMQ → Consumer Service → MySQL

---

## Components

### API Service
- Accepts HTTP requests from clients
- Validates input data
- Publishes events to RabbitMQ
- Does not directly access the database

---

### RabbitMQ
- Acts as a message broker
- Decouples API and Consumer services
- Stores messages safely until they are processed
- Helps in retrying failed messages

---

### Consumer Service
- Listens to messages from RabbitMQ
- Processes events asynchronously
- Saves data into MySQL
- Handles retries and failures

---

### MySQL Database
- Stores activity logs permanently
- Ensures data consistency and durability

---

## Message Processing Flow

1. Client sends a request to the API
2. API publishes an event to RabbitMQ
3. RabbitMQ sends the event to the consumer
4. Consumer processes the message
5. Data is saved into MySQL

---

## Failure Handling

- Messages are retried if processing fails
- Failed messages can be sent to a Dead Letter Queue
- Durable queues prevent message loss

---

## Scalability

- Multiple consumers can be added
- RabbitMQ distributes messages automatically
- API and Consumer can scale independently

---

## Security

- Secrets are stored in environment variables
- Input validation is done at the API layer
- Database access is restricted

---

## Summary

- Asynchronous communication
- Loose coupling between services
- Scalable and fault-tolerant design
