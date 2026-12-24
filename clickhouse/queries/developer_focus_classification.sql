-- CogniStream: Developer Focus Classification
-- Member 3 - Day 9
-- Uses project-defined focus ratio thresholds.

CREATE OR REPLACE VIEW cognistream.developer_focus_classification AS
SELECT
    developer_id,
    total_coding_sessions,
    total_coding_events,
    total_interruptions,
    focus_ratio_percent,
    context_switches_per_coding_hour,
    multiIf(
        focus_ratio_percent >= 80, 'High Focus',
        focus_ratio_percent >= 50, 'Moderate Focus',
        'Low Focus'
    ) AS focus_classification
FROM cognistream.developer_flow_state_summary;

-- Verify developer focus classifications
SELECT
    developer_id,
    focus_ratio_percent,
    focus_classification
FROM cognistream.developer_focus_classification
ORDER BY developer_id;
