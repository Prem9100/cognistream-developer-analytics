-- CogniStream: Advanced Developer Analytics
-- Member 3 - Day 4

CREATE DATABASE IF NOT EXISTS cognistream;

-- 1. Developer productivity summary
CREATE VIEW IF NOT EXISTS cognistream.developer_productivity_summary AS
SELECT
    developer_id,
    count() AS total_events,
    uniqExact(session_id) AS total_sessions,
    sum(duration_seconds) AS total_duration_seconds,
    sumIf(duration_seconds, event_type = 'coding') AS coding_duration_seconds,
    countIf(event_type = 'coding') AS coding_events,
    countIf(event_type = 'interruption') AS interruption_count,
    countIf(event_type = 'context_switch') AS context_switch_count,
    round(countIf(event_type = 'interruption') * 100.0 / count(), 2)
        AS interruption_rate_percent
FROM cognistream.developer_events
GROUP BY developer_id;

-- 2. Session-level activity and flow indicators
CREATE VIEW IF NOT EXISTS cognistream.session_activity_summary AS
SELECT
    developer_id,
    session_id,
    count() AS total_events,
    countIf(event_type = 'coding') AS coding_events,
    sumIf(duration_seconds, event_type = 'coding')
        AS coding_duration_seconds,
    countIf(event_type = 'interruption') AS interruption_count,
    countIf(event_type = 'context_switch') AS context_switch_count,
    min(event_timestamp) AS session_start,
    max(event_timestamp) AS session_end
FROM cognistream.developer_events
GROUP BY developer_id, session_id;

-- 3. Hourly interruption analysis (UTC)
CREATE VIEW IF NOT EXISTS cognistream.hourly_interruption_summary AS
SELECT
    toHour(event_timestamp) AS hour_utc,
    count() AS interruption_count,
    sum(duration_seconds) AS interruption_duration_seconds,
    uniqExact(developer_id) AS affected_developers
FROM cognistream.developer_events
WHERE event_type = 'interruption'
GROUP BY hour_utc;

-- 4. Event source performance
CREATE VIEW IF NOT EXISTS cognistream.source_activity_summary AS
SELECT
    source,
    count() AS total_events,
    sum(duration_seconds) AS total_duration_seconds,
    countIf(event_type = 'coding') AS coding_events,
    countIf(event_type = 'interruption') AS interruption_count,
    countIf(event_type = 'context_switch') AS context_switch_count,
    uniqExact(developer_id) AS active_developers
FROM cognistream.developer_events
GROUP BY source;

-- 5. Developer activity ranking by coding duration
CREATE VIEW IF NOT EXISTS cognistream.developer_coding_ranking AS
SELECT
    developer_id,
    sumIf(duration_seconds, event_type = 'coding')
        AS coding_duration_seconds,
    countIf(event_type = 'coding') AS coding_events,
    dense_rank() OVER (
        ORDER BY sumIf(duration_seconds, event_type = 'coding') DESC
    ) AS coding_duration_rank
FROM cognistream.developer_events
GROUP BY developer_id;

-- 6. Verify analytical views
SELECT * FROM cognistream.developer_productivity_summary
ORDER BY developer_id;

SELECT * FROM cognistream.session_activity_summary
ORDER BY developer_id, session_id;

SELECT * FROM cognistream.hourly_interruption_summary
ORDER BY hour_utc;

SELECT * FROM cognistream.source_activity_summary
ORDER BY source;

SELECT * FROM cognistream.developer_coding_ranking
ORDER BY coding_duration_rank;
