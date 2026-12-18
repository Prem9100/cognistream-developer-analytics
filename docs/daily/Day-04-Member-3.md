# Day 4 – Member 3: Advanced ClickHouse Analytics

**Project:** CogniStream – Developer Flow-State & Cognitive Load Analytics  
**Member:** Pilyanam Pravallika Priyadarshini  
**Role:** ClickHouse + SQL / Data Engineering  
**Date:** 18 December 2026

## Objectives
- Develop advanced analytical SQL queries.
- Analyze developer productivity and coding activity.
- Analyze session-level event metrics.
- Identify hourly interruption patterns.
- Create reusable ClickHouse analytical views.

## Implementation

Created `clickhouse/queries/advanced_analytics.sql`.

Implemented five analytical views:

1. `developer_productivity_summary`
   - Total events and sessions.
   - Coding duration.
   - Interruption counts.
   - Context-switch counts.
   - Interruption rate.

2. `session_activity_summary`
   - Session event counts.
   - Coding duration.
   - Interruptions and context switches.
   - Session start and end timestamps.

3. `hourly_interruption_summary`
   - Hourly interruption counts.
   - Interruption duration.
   - Number of affected developers.

4. `source_activity_summary`
   - GitHub, IDE and Slack activity.
   - Event counts and durations.
   - Coding, interruption and context-switch counts.

5. `developer_coding_ranking`
   - Developer coding duration.
   - Coding event counts.
   - Ranking based on coding duration.

## Database Verification

- ClickHouse version: 26.11.20.21
- Database: cognistream
- Total event records: 34
- Unique event IDs: 34
- Developers analyzed: 5
- Session records summarized: 28
- Event sources: GITHUB, IDE, SLACK
- Analytical views created: 5

## Testing

Executed the advanced SQL file using clickhouse-client.

All five analytical views were created successfully and returned query results.

Verified using:

```powershell
docker exec cognistream-clickhouse clickhouse-client --query "SHOW TABLES FROM cognistream"

docker exec cognistream-clickhouse clickhouse-client --query "SELECT count(), uniqExact(event_id) FROM cognistream.developer_events"
```

## Outcome

Advanced ClickHouse analytical views were implemented and tested successfully. Existing event records were preserved, and developer productivity, session activity, hourly interruptions and source-level activity can now be queried.

## Day 4 Status

Completed successfully.
