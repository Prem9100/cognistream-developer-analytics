CREATE DATABASE IF NOT EXISTS cognistream;

CREATE TABLE IF NOT EXISTS cognistream.developer_events
(
    event_id UUID DEFAULT generateUUIDv4(),
    developer_id String,
    session_id String,
    event_type LowCardinality(String),
    event_timestamp DateTime64(3),
    source LowCardinality(String),
    duration_seconds UInt32 DEFAULT 0,
    metadata String DEFAULT ''
)
ENGINE = MergeTree()
PARTITION BY toYYYYMM(event_timestamp)
ORDER BY (developer_id, event_timestamp, event_id);
