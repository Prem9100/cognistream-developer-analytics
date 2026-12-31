-- CogniStream: Analytics Quality Checks
-- Day 14 - Member 3 (ClickHouse + SQL)

SELECT
    'Duplicate event IDs' AS check_name,
    count() - uniqExact(event_id) AS failed_records,
    if(count() - uniqExact(event_id) = 0, 'PASS', 'FAIL') AS status
FROM cognistream.developer_events

UNION ALL

SELECT
    'Blank required identifiers',
    countIf(
        developer_id = ''
        OR session_id = ''
        OR event_id = toUUID('00000000-0000-0000-0000-000000000000')
    ),
    if(
        countIf(
            developer_id = ''
            OR session_id = ''
            OR event_id = toUUID('00000000-0000-0000-0000-000000000000')
        ) = 0,
        'PASS', 'FAIL'
    )
FROM cognistream.developer_events

UNION ALL

SELECT
    'Invalid event sources',
    countIf(source NOT IN ('GITHUB', 'SLACK', 'IDE')),
    if(countIf(source NOT IN ('GITHUB', 'SLACK', 'IDE')) = 0, 'PASS', 'FAIL')
FROM cognistream.developer_events

UNION ALL

SELECT
    'Invalid session focus ratios',
    countIf(
        focus_ratio_percent < 0
        OR focus_ratio_percent > 100
        OR interrupted_coding_seconds > coding_duration_seconds
    ),
    if(
        countIf(
            focus_ratio_percent < 0
            OR focus_ratio_percent > 100
            OR interrupted_coding_seconds > coding_duration_seconds
        ) = 0,
        'PASS', 'FAIL'
    )
FROM cognistream.session_flow_state_summary

UNION ALL

SELECT
    'Invalid developer focus ratios',
    countIf(
        focus_ratio_percent < 0
        OR focus_ratio_percent > 100
        OR total_interrupted_coding_seconds > total_coding_duration_seconds
    ),
    if(
        countIf(
            focus_ratio_percent < 0
            OR focus_ratio_percent > 100
            OR total_interrupted_coding_seconds > total_coding_duration_seconds
        ) = 0,
        'PASS', 'FAIL'
    )
FROM cognistream.developer_flow_state_summary

UNION ALL

SELECT
    'Invalid daily focus ratios',
    countIf(focus_ratio_percent < 0 OR focus_ratio_percent > 100),
    if(
        countIf(focus_ratio_percent < 0 OR focus_ratio_percent > 100) = 0,
        'PASS', 'FAIL'
    )
FROM cognistream.developer_daily_productivity_trends

UNION ALL

SELECT
    'Invalid weekly focus ratios',
    countIf(focus_ratio_percent < 0 OR focus_ratio_percent > 100),
    if(
        countIf(focus_ratio_percent < 0 OR focus_ratio_percent > 100) = 0,
        'PASS', 'FAIL'
    )
FROM cognistream.developer_weekly_productivity_trends;

-- Compare raw coding event count with daily analytics count.

SELECT
    'Raw versus daily coding events' AS check_name,
    raw_count,
    analytics_count,
    if(raw_count = analytics_count, 'PASS', 'FAIL') AS status
FROM
(
    SELECT
        (SELECT countIf(event_type = 'coding')
         FROM cognistream.developer_events) AS raw_count,
        (SELECT sum(coding_events)
         FROM cognistream.developer_daily_productivity_trends) AS analytics_count
);
