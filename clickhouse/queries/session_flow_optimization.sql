-- CogniStream Day 15: Optimized session flow-state analytics
-- Combines coding and interruption aggregation into one table scan.

CREATE OR REPLACE VIEW cognistream.session_flow_state_summary_optimized AS

WITH
session_metrics AS
(
    SELECT
        developer_id,
        session_id,
        countIf(event_type = 'coding') AS coding_events,
        sumIf(duration_seconds, event_type = 'coding')
            AS coding_duration_seconds,
        countIf(event_type = 'interruption') AS interruption_count,
        sumIf(duration_seconds, event_type = 'interruption')
            AS interruption_duration_seconds
    FROM cognistream.developer_events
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
    c.interruption_count AS interruption_count,
    c.interruption_duration_seconds AS interruption_duration_seconds,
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
            c.interruption_count * 3600.0
                / c.coding_duration_seconds,
            2
        ),
        0
    ) AS context_switches_per_coding_hour
FROM session_metrics AS c
LEFT JOIN overlap AS o
    ON c.developer_id = o.developer_id
    AND c.session_id = o.session_id
WHERE c.coding_events > 0;


