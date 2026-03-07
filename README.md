# Event-Driven Architecture Project

## What Is This Project?

This system logs **user activity events**.

Instead of directly saving data to the database:

* The API sends an **event**
* RabbitMQ holds the event
* A **consumer service** processes it
* The event is saved into MySQL

This approach is used in **real production systems**.

---

## Why Event-Driven Architecture?

Traditional systems:

```
API → Database
```

Problem:

* Slow
* Hard to scale
* Tight coupling

Event-driven systems:

```
API → Queue → Consumer → Database
```

Benefits:

* Faster API responses
* Better scalability
* Easy to add new features later

---

## Tools You Need (Install First)

### Required Software

| Tool         | Purpose              |
| ------------ | -------------------- |
| Python 3.10+ | Run API and consumer |
| RabbitMQ     | Message broker       |
| MySQL        | Database             |
| Git          | Version control      |

---

## Project Folder Structure

```
Event-Driven-Architecture/
│
├── src/
│   ├── api/          # API (Producer)
│   ├── consumer/     # Consumer (Worker)
│   ├── services/     # Business logic
│   ├── utils/        # Helper functions
│   └── models/       # Database models
│
├── tests/
├── .env
├── requirements.txt
└── README.md
```

---

## Step 1 – Clone the Project

```bash
git clone <your-repo-url>
cd Event-Driven-Architecture
```

---

## Step 2 – Create Virtual Environment

```bash
python -m venv venv
venv\Scripts\activate   # Windows
```

---

## Step 3 – Install Python Dependencies

```bash
pip install -r requirements.txt
```

---

## Step 4 – Setup RabbitMQ (Local)

### 🔹 Install RabbitMQ

Download from:

```
https://www.rabbitmq.com/download.html
```

### 🔹 Start RabbitMQ Server (Windows)

```bash
rabbitmq-service start
```

### 🔹 Open RabbitMQ Dashboard

```
http://localhost:15672
```

Login:

```
username: guest
password: guest
```

---

## Step 5 – Setup MySQL (Local)

### Install MySQL

Download:

```
https://dev.mysql.com/downloads/mysql/
```

### Login to MySQL

```bash
mysql -u root -p
```

---

### Create Database

```sql
CREATE DATABASE activity_db;
USE activity_db;
```

---

### 🔹 Create Table

Move to Project folder and open the cmd prompt and run this command

```sql
 mysql -u root -p < init.sql
```
Enter your MySQL password when prompted.

---

## Step 6 – Configure Environment Variables

Create `.env` file in **project root**:

```env
# RabbitMQ Configuration
RABBITMQ_USER=app_user
RABBITMQ_PASS=app_password
RABBITMQ_HOST=localhost

# MySQL Configuration
MYSQL_ROOT_PASSWORD=root_password
MYSQL_USER=app_user
MYSQL_PASSWORD=app_password
MYSQL_DATABASE=activity_db
MYSQL_HOST=localhost
```

---

## Step 7 – Start API (Producer)

```bash
python -m src.api.app
```

API runs on:

```
http://localhost:8000
```

---

## Step 8 – Start Consumer (Worker)

Open **another terminal**:

```bash
python -m src.consumer.worker
```

Output:

```
Consumer started. Waiting for messages...
```

---

## Step 9 – Test Health Check

```bash
curl http://localhost:8000/health
```

Response:

```json
{
  "status": "UP",
  "service": "activity-event-api",
  "checks": {
    "rabbitmq": "UP"
  }
}
```

---

## Step 10 – Send Test Event

```bash
curl -X POST http://localhost:8000/api/v1/activity-events \
-H "Content-Type: application/json" \
-d '{
  "event_id": "550e8400-e29b-41d4-a716-446655440000",
  "user_id": "user01",
  "event_type": "user.login",
  "timestamp": "2023-10-27T10:30:00Z",
  "payload": {
    "device": "mobile"
  }
}'
```
> [!NOTE]
> `event_id` must be a valid UUID. `timestamp` must be ISO 8601.

---

## Step 11 – Verify Data in MySQL

```sql
SELECT * FROM activity_logs;
```

You should see the event stored.

---

## Docker Setup

1. Run the command 

docker compose up --build

## How Everything Works Internally

1. API receives HTTP request
2. API publishes message to RabbitMQ
3. RabbitMQ stores the message
4. Consumer listens to the queue
5. Consumer processes message
6. Data is saved in MySQL

---

## Common Beginner Mistakes

| Problem                | Fix                   |
| ---------------------- | --------------------- |
| `.env` not loading     | Use `python-dotenv`   |
| RabbitMQ auth error    | Use `guest/guest`     |
| MySQL connection error | Check DB name         |
| Module not found       | Run using `python -m` |

---
