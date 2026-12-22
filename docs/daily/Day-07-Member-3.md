# CogniStream - Day 7 Documentation
## Member 3: Pilyanam Pravallika Priyadarshini
### Role: ClickHouse Database and SQL Analytics
### Date: 22 December 2026
### Week 2 - Day 2

## Work Completed

Developed advanced ClickHouse SQL analytics for developer flow-state and context-switching analysis.

## SQL Views Created

1. session_flow_state_summary
2. developer_flow_state_summary
3. interruption_pattern_summary
4. context_switching_summary

## Analytics Implemented

- Coding duration by developer and session.
- Interruption count and duration.
- Estimated interrupted coding time.
- Estimated uninterrupted coding time.
- Developer focus ratio percentage.
- Context switches per coding hour.
- Hourly interruption trends by source.

## Validation Results

- Four analytical views created successfully.
- Five coding sessions analyzed.
- Three developers identified.
- Seven interruptions identified.
- Total coding duration: 17,259 seconds.
- Interrupted coding time: 1,329 seconds.
- Uninterrupted coding time: 12,874 seconds.

## Key Observation

DEV001 recorded a 90.64% focus ratio and 1.77 context switches per coding hour across two coding sessions.

## Files Created

- clickhouse/queries/flow_state_analytics.sql
- docs/daily/Day-07-Member-3.md

## Outcome

Successfully implemented and validated advanced SQL analytics for measuring developer focus, interruptions, and context switching using ClickHouse.

Note: Interrupted coding time is an estimate based on pairwise interval overlaps. Overlapping interruption intervals may be counted more than once.
