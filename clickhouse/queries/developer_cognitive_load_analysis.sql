-- CogniStream: Developer Cognitive Load Analysis
-- Day 10 - Member 3 (ClickHouse + SQL)

CREATE OR REPLACE VIEW cognistream.developer_cognitive_load_analysis AS
SELECT
    *,
    multiIf(
        interruption_frequency_per_hour >= 4
            OR coding_time_lost_percent >= 20,
        'High Cognitive Load',

        interruption_frequency_per_hour >= 2
            OR coding_time_lost_percent >= 10,
        'Moderate Cognitive Load',

        'Low Cognitive Load'
    ) AS cognitive_load_classification
FROM
(
    SELECT
        developer_id,
        total_coding_sessions,
        total_coding_events,
        total_interruptions,
        total_coding_duration_seconds,
        total_interruption_duration_seconds,
        total_interrupted_coding_seconds,

        context_switches_per_coding_hour
            AS interruption_frequency_per_hour,

        if(
            total_interruptions > 0,
            round(
                total_interruption_duration_seconds
                / total_interruptions,
                2
            ),
            0
        ) AS average_interruption_duration_seconds,

        if(
            total_coding_duration_seconds > 0,
            round(
                100.0 * total_interrupted_coding_seconds
                / total_coding_duration_seconds,
                2
            ),
            0
        ) AS coding_time_lost_percent

    FROM cognistream.developer_flow_state_summary
);
