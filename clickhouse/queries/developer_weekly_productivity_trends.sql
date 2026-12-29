-- CogniStream: Weekly Developer Productivity Trends
-- Member 3 - Day 11
-- Aggregate daily productivity metrics into calendar weeks.
-- Compare each week with the immediately preceding week.

CREATE OR REPLACE VIEW cognistream.developer_weekly_productivity_trends AS

WITH weekly_metrics AS
(
    SELECT
        developer_id,
        toStartOfWeek(event_date, 1) AS week_start,

        sum(coding_events) AS coding_events,
        sum(interruption_count) AS interruption_count,
        sum(commit_count) AS commit_count,

        sum(coding_duration_seconds) AS coding_duration_seconds,
        sum(interruption_duration_seconds) AS interruption_duration_seconds,
        sum(interrupted_coding_seconds) AS interrupted_coding_seconds,
        sum(uninterrupted_coding_seconds) AS uninterrupted_coding_seconds

    FROM cognistream.developer_daily_productivity_trends
    GROUP BY developer_id, week_start
),

weekly_calculated AS
(
    SELECT
        *,
        round(coding_duration_seconds / 3600.0, 2)
            AS coding_hours,

        round(uninterrupted_coding_seconds / 3600.0, 2)
            AS uninterrupted_coding_hours,

        round(
            if(
                coding_duration_seconds > 0,
                uninterrupted_coding_seconds * 100.0
                    / coding_duration_seconds,
                0
            ),
            2
        ) AS focus_ratio_percent,

        round(
            if(
                coding_duration_seconds > 0,
                interruption_count * 3600.0
                    / coding_duration_seconds,
                0
            ),
            2
        ) AS context_switches_per_coding_hour

    FROM weekly_metrics
),

previous_week AS
(
    SELECT
        developer_id,
        toUInt8(1) AS has_previous_week,
        addWeeks(week_start, 1) AS week_start,
        coding_hours AS previous_week_coding_hours,
        commit_count AS previous_week_commit_count,
        focus_ratio_percent AS previous_week_focus_ratio_percent

    FROM weekly_calculated
)

SELECT
    w.developer_id,
    w.week_start,

    w.coding_events,
    w.interruption_count,
    w.commit_count,

    w.coding_duration_seconds,
    w.interruption_duration_seconds,
    w.interrupted_coding_seconds,
    w.uninterrupted_coding_seconds,

    w.coding_hours,
    w.uninterrupted_coding_hours,
    w.focus_ratio_percent,
    w.context_switches_per_coding_hour,

    p.previous_week_coding_hours,
    p.previous_week_commit_count,
    p.previous_week_focus_ratio_percent,

    if(
        p.previous_week_coding_hours > 0,
        round(
            (
                w.coding_hours - p.previous_week_coding_hours
            ) * 100.0 / p.previous_week_coding_hours,
            2
        ),
        CAST(NULL, 'Nullable(Float64)')
    ) AS coding_hours_change_percent,

    if(
        p.previous_week_commit_count > 0,
        round(
            (
                toFloat64(w.commit_count)
                - toFloat64(p.previous_week_commit_count)
            ) * 100.0 / p.previous_week_commit_count,
            2
        ),
        CAST(NULL, 'Nullable(Float64)')
    ) AS commit_count_change_percent,

    if(
        p.has_previous_week = 1,
        round(
            w.focus_ratio_percent
                - p.previous_week_focus_ratio_percent,
            2
        ),
        CAST(NULL, 'Nullable(Float64)')
    ) AS focus_ratio_change_percentage_points

FROM weekly_calculated AS w

LEFT JOIN previous_week AS p
    ON w.developer_id = p.developer_id
    AND w.week_start = p.week_start

ORDER BY w.week_start, w.developer_id;

-- Verify weekly productivity trends.
SELECT *
FROM cognistream.developer_weekly_productivity_trends
ORDER BY week_start, developer_id;
