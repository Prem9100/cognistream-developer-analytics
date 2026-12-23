-- CogniStream: Daily Developer Productivity Trends
-- Member 3 - Day 8
-- Merge overlapping coding and interruption intervals before calculating focus.

CREATE OR REPLACE VIEW cognistream.developer_daily_productivity_trends AS

WITH
raw_daily AS
(
    SELECT
        developer_id,
        toDate(event_timestamp) AS event_date,
        countIf(event_type = 'coding') AS coding_events,
        countIf(event_type = 'interruption') AS interruption_count,
        countIf(event_type = 'commit') AS commit_count,
        sumIf(duration_seconds, event_type = 'interruption')
            AS raw_interruption_duration_seconds
    FROM cognistream.developer_events
    GROUP BY developer_id, event_date
),

interval_source AS
(
    SELECT
        developer_id,
        session_id,
        toDate(event_timestamp) AS event_date,
        event_type AS interval_type,
        event_timestamp AS interval_start,
        addSeconds(event_timestamp, toInt64(duration_seconds))
            AS interval_end
    FROM cognistream.developer_events
    WHERE event_type IN ('coding', 'interruption')
      AND duration_seconds > 0
),

ordered_intervals AS
(
    SELECT
        *,
        row_number() OVER
        (
            PARTITION BY developer_id, session_id, event_date, interval_type
            ORDER BY interval_start, interval_end
        ) AS interval_number,

        max(interval_end) OVER
        (
            PARTITION BY developer_id, session_id, event_date, interval_type
            ORDER BY interval_start, interval_end
            ROWS BETWEEN UNBOUNDED PRECEDING AND 1 PRECEDING
        ) AS previous_max_end
    FROM interval_source
),

marked_intervals AS
(
    SELECT
        *,
        if(
            interval_number = 1 OR interval_start > previous_max_end,
            1,
            0
        ) AS new_group
    FROM ordered_intervals
),

numbered_intervals AS
(
    SELECT
        *,
        sum(new_group) OVER
        (
            PARTITION BY developer_id, session_id, event_date, interval_type
            ORDER BY interval_start, interval_end
            ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW
        ) AS interval_group
    FROM marked_intervals
),

merged_intervals AS
(
    SELECT
        developer_id,
        session_id,
        event_date,
        interval_type,
        min(interval_start) AS merged_start,
        max(interval_end) AS merged_end
    FROM numbered_intervals
    GROUP BY
        developer_id,
        session_id,
        event_date,
        interval_type,
        interval_group
),

coding_daily AS
(
    SELECT
        developer_id,
        event_date,
        sum(dateDiff('second', merged_start, merged_end))
            AS coding_duration_seconds
    FROM merged_intervals
    WHERE interval_type = 'coding'
    GROUP BY developer_id, event_date
),

interruptions_daily AS
(
    SELECT
        developer_id,
        event_date,
        sum(dateDiff('second', merged_start, merged_end))
            AS unique_interruption_duration_seconds
    FROM merged_intervals
    WHERE interval_type = 'interruption'
    GROUP BY developer_id, event_date
),

overlap_daily AS
(
    SELECT
        c.developer_id AS developer_id,
        c.event_date AS event_date,

        sum(
            dateDiff(
                'second',
                greatest(c.merged_start, i.merged_start),
                least(c.merged_end, i.merged_end)
            )
        ) AS interrupted_coding_seconds

    FROM merged_intervals AS c
    INNER JOIN merged_intervals AS i
        ON c.developer_id = i.developer_id
        AND c.session_id = i.session_id
        AND c.event_date = i.event_date

    WHERE c.interval_type = 'coding'
      AND i.interval_type = 'interruption'
      AND greatest(c.merged_start, i.merged_start)
          < least(c.merged_end, i.merged_end)

    GROUP BY c.developer_id, c.event_date
)

SELECT
    r.developer_id AS developer_id,
    r.event_date AS event_date,
    r.coding_events AS coding_events,
    r.interruption_count AS interruption_count,
    r.commit_count AS commit_count,

    ifNull(c.coding_duration_seconds, 0)
        AS coding_duration_seconds,

    r.raw_interruption_duration_seconds
        AS interruption_duration_seconds,

    ifNull(i.unique_interruption_duration_seconds, 0)
        AS unique_interruption_duration_seconds,

    ifNull(o.interrupted_coding_seconds, 0)
        AS interrupted_coding_seconds,

    greatest(
        toInt64(0),
        toInt64(ifNull(c.coding_duration_seconds, 0))
            - ifNull(o.interrupted_coding_seconds, 0)
    ) AS uninterrupted_coding_seconds,

    round(ifNull(c.coding_duration_seconds, 0) / 3600.0, 2)
        AS coding_hours,

    round(
        greatest(
            toInt64(0),
            toInt64(ifNull(c.coding_duration_seconds, 0))
                - ifNull(o.interrupted_coding_seconds, 0)
        ) / 3600.0,
        2
    ) AS uninterrupted_coding_hours,

    round(
        if(
            ifNull(c.coding_duration_seconds, 0) > 0,
            100.0 * greatest(
                toInt64(0),
                toInt64(c.coding_duration_seconds)
                    - ifNull(o.interrupted_coding_seconds, 0)
            ) / c.coding_duration_seconds,
            0
        ),
        2
    ) AS focus_ratio_percent,

    round(
        if(
            ifNull(c.coding_duration_seconds, 0) > 0,
            r.interruption_count * 3600.0
                / c.coding_duration_seconds,
            0
        ),
        2
    ) AS context_switches_per_coding_hour

FROM raw_daily AS r

LEFT JOIN coding_daily AS c
    ON r.developer_id = c.developer_id
    AND r.event_date = c.event_date

LEFT JOIN interruptions_daily AS i
    ON r.developer_id = i.developer_id
    AND r.event_date = i.event_date

LEFT JOIN overlap_daily AS o
    ON r.developer_id = o.developer_id
    AND r.event_date = o.event_date;


-- Verify daily developer productivity trends
SELECT *
FROM cognistream.developer_daily_productivity_trends
ORDER BY event_date, developer_id;
