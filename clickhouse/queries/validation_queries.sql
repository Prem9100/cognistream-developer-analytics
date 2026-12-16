-- CogniStream: ClickHouse Data Validation Queries

-- 1. Verify table structure
DESCRIBE TABLE cognistream.developer_events;

-- 2. Count total developer events
SELECT count() AS total_events
FROM cognistream.developer_events;

-- 3. Count events by source
SELECT
    source,
    count() AS total_events
FROM cognistream.developer_events
GROUP BY source
ORDER BY source;

-- 4. Count events by event type
SELECT
    event_type,
    count() AS total_events,
    sum(duration_seconds) AS total_duration_seconds
FROM cognistream.developer_events
GROUP BY event_type
ORDER BY event_type;

-- 5. Check duplicate event IDs
SELECT
    count() AS total_records,
    uniqExact(event_id) AS unique_event_ids,
    count() - uniqExact(event_id) AS duplicate_event_ids
FROM cognistream.developer_events;

-- 6. Check empty required text fields
SELECT
    countIf(developer_id = '') AS empty_developer_ids,
    countIf(session_id = '') AS empty_session_ids,
    countIf(event_type = '') AS empty_event_types,
    countIf(source = '') AS empty_sources
FROM cognistream.developer_events;

-- 7. Check invalid event sources
SELECT countIf(source NOT IN ('GITHUB', 'SLACK', 'IDE')) AS invalid_sources
FROM cognistream.developer_events;

-- 8. Analyze developer activity
SELECT
    developer_id,
    count() AS total_events,
    sum(duration_seconds) AS total_duration_seconds
FROM cognistream.developer_events
GROUP BY developer_id
ORDER BY developer_id;

-- 9. Check event timestamp range
SELECT
    min(event_timestamp) AS first_event,
    max(event_timestamp) AS last_event
FROM cognistream.developer_events;
