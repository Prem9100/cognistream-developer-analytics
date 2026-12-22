-- CogniStream: Advanced Flow-State Analytics
-- Member 3 - Day 7

DROP VIEW IF EXISTS cognistream.session_flow_state_summary;

CREATE VIEW cognistream.session_flow_state_summary AS
WITH
coding AS
(
    SELECT
        developer_id,
        session_id,
        count() AS coding_events,
        sum(duration_seconds) AS coding_duration_seconds
    FROM cognistream.developer_events
    WHERE event_type = 'coding'
    GROUP BY developer_id, session_id
),
interruptions AS
(
    SELECT
        developer_id,
        session_id,
        count() AS interruption_count,
        sum(duration_seconds) AS interruption_duration_seconds
    FROM cognistream.developer_events
    WHERE event_type = 'interruption'
    GROUP BY developer_id, session_id
),
overlap AS
(
    SELECT
        c.developer_id AS developer_id,
        c.session_id AS session_id,
        sum(
            greatest(
                toInt64(0),
                dateDiff(
                    'second',
                    greatest(c.event_timestamp, i.event_timestamp),
                    least(
                        addSeconds(c.event_timestamp, toInt64(c.duration_seconds)),
                        addSeconds(i.event_timestamp, toInt64(i.duration_seconds))
                    )
                )
            )
        ) AS interrupted_coding_seconds
    FROM cognistream.developer_events AS c
    INNER JOIN cognistream.developer_events AS i
        ON c.developer_id = i.developer_id
        AND c.session_id = i.session_id
    WHERE c.event_type = 'coding'
      AND i.event_type = 'interruption'
    GROUP BY c.developer_id, c.session_id
)
SELECT
    c.developer_id AS developer_id,
    c.session_id AS session_id,
    c.coding_events AS coding_events,
    c.coding_duration_seconds AS coding_duration_seconds,
    ifNull(i.interruption_count, 0) AS interruption_count,
    ifNull(i.interruption_duration_seconds, 0) AS interruption_duration_seconds,
    ifNull(o.interrupted_coding_seconds, 0) AS interrupted_coding_seconds,
    greatest(
        toInt64(0),
        toInt64(c.coding_duration_seconds)
            - ifNull(o.interrupted_coding_seconds, 0)
    ) AS estimated_uninterrupted_coding_seconds,
    if(
        c.coding_duration_seconds > 0,
        round(
            greatest(
                0,
                100.0 * (
                    c.coding_duration_seconds
                    - ifNull(o.interrupted_coding_seconds, 0)
                ) / c.coding_duration_seconds
            ),
            2
        ),
        0
    ) AS focus_ratio_percent,
    if(
        c.coding_duration_seconds > 0,
        round(
            ifNull(i.interruption_count, 0) * 3600.0
                / c.coding_duration_seconds,
            2
        ),
        0
    ) AS context_switches_per_coding_hour
FROM coding AS c
LEFT JOIN interruptions AS i
    ON c.developer_id = i.developer_id
    AND c.session_id = i.session_id
LEFT JOIN overlap AS o
    ON c.developer_id = o.developer_id
    AND c.session_id = o.session_id;


-- 2. Developer-level flow-state summary

CREATE VIEW IF NOT EXISTS cognistream.developer_flow_state_summary AS
SELECT
    developer_id,
    count() AS total_coding_sessions,
    sum(coding_events) AS total_coding_events,
    sum(interruption_count) AS total_interruptions,
    sum(coding_duration_seconds) AS total_coding_duration_seconds,
    sum(interruption_duration_seconds) AS total_interruption_duration_seconds,
    sum(interrupted_coding_seconds) AS total_interrupted_coding_seconds,
    sum(estimated_uninterrupted_coding_seconds)
        AS total_uninterrupted_coding_seconds,
    round(
        if(
            sum(coding_duration_seconds) > 0,
            100.0 * sum(estimated_uninterrupted_coding_seconds)
                / sum(coding_duration_seconds),
            0
        ),
        2
    ) AS focus_ratio_percent,
    round(
        if(
            sum(coding_duration_seconds) > 0,
            sum(interruption_count) * 3600.0
                / sum(coding_duration_seconds),
            0
        ),
        2
    ) AS context_switches_per_coding_hour
FROM cognistream.session_flow_state_summary
GROUP BY developer_id;


-- 3. Hourly interruption patterns

CREATE VIEW IF NOT EXISTS cognistream.interruption_pattern_summary AS
SELECT
    toHour(event_timestamp) AS hour_utc,
    source,
    count() AS interruption_count,
    sum(duration_seconds) AS total_interruption_duration_seconds,
    uniqExact(developer_id) AS affected_developers,
    uniqExact(session_id) AS affected_sessions
FROM cognistream.developer_events
WHERE event_type = 'interruption'
GROUP BY hour_utc, source;


-- 4. Context-switching summary

CREATE VIEW IF NOT EXISTS cognistream.context_switching_summary AS
SELECT
    developer_id,
    session_id,
    interruption_count AS context_switch_count,
    coding_duration_seconds,
    context_switches_per_coding_hour,
    focus_ratio_percent
FROM cognistream.session_flow_state_summary;


-- 5. Verification

SELECT * FROM cognistream.session_flow_state_summary
ORDER BY developer_id, session_id;

SELECT * FROM cognistream.developer_flow_state_summary
ORDER BY developer_id;

SELECT * FROM cognistream.interruption_pattern_summary
ORDER BY hour_utc, source;

SELECT * FROM cognistream.context_switching_summary
ORDER BY developer_id, session_id;
