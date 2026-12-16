# CogniStream Developer Event Schema

## Common Event Structure

Every developer activity event must contain the following eight fields.

| Field | Data Type | Description |
|---|---|---|
| event_id | String (UUID) | Unique event identifier |
| developer_id | String | Developer identifier |
| session_id | String | Developer session identifier |
| event_type | String | Type of developer activity |
| event_timestamp | ISO 8601 String | Event date and time in UTC |
| source | String | Event source: GITHUB, SLACK or IDE |
| duration_seconds | Integer | Duration of the event in seconds |
| metadata | String | Additional event description |

## Event Sources

- GITHUB: commit and pull_request events.
- SLACK: interruption and message events.
- IDE: coding and context_switch events.

## Example Event

{
    "event_id": "unique-uuid",
    "developer_id": "DEV001",
    "session_id": "SESSION001",
    "event_type": "coding",
    "event_timestamp": "2026-12-16T10:30:00+00:00",
    "source": "IDE",
    "duration_seconds": 1800,
    "metadata": "Developer completed a coding session"
}

## Purpose

This common schema ensures consistent event structures across Python data processing, ClickHouse storage and dashboard analytics.
