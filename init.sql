-- init.sql: Executed by MySQL on container startup for database initialization
CREATE DATABASE IF NOT EXISTS activity_db;
USE activity_db;

CREATE TABLE IF NOT EXISTS activity_logs (
    id VARCHAR(36) PRIMARY KEY,           -- Stores the unique event_id
    user_id VARCHAR(255) NOT NULL,       -- ID of the user associated with the event
    event_type VARCHAR(255) NOT NULL,    -- Type of event (e.g., 'user.login', 'user.purchase')
    timestamp DATETIME NOT NULL,         -- Original timestamp of the event
    source_ip VARCHAR(45),               -- IP address from which the event originated
    payload JSON,                        -- JSON object for event-specific details
    processed_at DATETIME DEFAULT CURRENT_TIMESTAMP, -- When the event was processed by the consumer
    INDEX idx_user_id (user_id),         -- Index for efficient querying by user
    INDEX idx_event_type (event_type),   -- Index for efficient querying by event type
    INDEX idx_timestamp (timestamp)      -- Index for efficient time-based queries
);
