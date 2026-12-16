# CogniStream – Daily Development Documentation

**Date:** 16 December 2026
**Week:** Week 1
**Day:** Day 2

**Member Name:** Pilyanam Pravallika Priyadarshini
**Member Number:** Member 3
**Role:** ClickHouse + SQL / Data Engineering
**Branch:** member-3-clickhouse-sql

## 1. Daily Objective

Review the existing ClickHouse developer events schema, prepare SQL validation queries, and verify database records.

## 2. Tasks Completed

- Switched to the Member 3 Git branch.
- Reviewed the existing developer_events table schema.
- Verified compatibility with the common eight-field developer event structure.
- Created SQL validation queries.
- Restarted the existing ClickHouse Docker container.
- Verified ClickHouse HTTP connectivity.
- Executed all nine SQL validation checks.
- Verified event counts, sources, event types and developer activity.

## 3. Technologies Used

- ClickHouse 26.11.20.21
- Docker
- ClickHouse SQL
- PowerShell
- Git and GitHub

## 4. Database Schema Review

Database: cognistream

Table: developer_events

Fields:
- event_id
- developer_id
- session_id
- event_type
- event_timestamp
- source
- duration_seconds
- metadata

The schema supports the common eight-field event structure.

## 5. SQL Validation

File: clickhouse/queries/validation_queries.sql

Nine checks were prepared and executed:

1. Table structure verification.
2. Total event count.
3. Event count by source.
4. Event count and duration by event type.
5. Duplicate event ID detection.
6. Empty required text field checks.
7. Invalid event source detection.
8. Developer activity analysis.
9. Event timestamp range verification.

## 6. Validation Results

Total events: 4

Unique event IDs: 4

Duplicate event IDs: 0

Empty required fields: 0

Invalid sources: 0

### Events by Source

| Source | Events |
|---|---:|
| GITHUB | 1 |
| IDE | 2 |
| SLACK | 1 |

### Events by Type

| Event Type | Count | Duration (seconds) |
|---|---:|---:|
| coding | 2 | 4200 |
| context_switch | 1 | 60 |
| interruption | 1 | 120 |

### Developer Activity

| Developer | Events | Duration (seconds) |
|---|---:|---:|
| DEV001 | 2 | 1920 |
| DEV002 | 2 | 2460 |

Total recorded duration: 4380 seconds.

## 7. Challenges and Solutions

The ClickHouse Docker container was stopped when SQL validation was attempted.

Solution:
- Checked the existing container status.
- Restarted the existing container.
- Verified the HTTP endpoint returned Ok.
- Successfully executed the validation queries.

## 8. Files Created

- clickhouse/queries/validation_queries.sql
- docs/daily/Day-02-Member-3.md

## 9. Day 2 Outcome

Successfully reviewed the ClickHouse schema and executed nine SQL validation checks. All checks passed against the four existing sample records.

## 10. Next Working Day Plan

- Coordinate with Member 2 to prepare event data ingestion.
- Load generated developer events into ClickHouse.
- Validate the imported records.
- Prepare analytical queries for developer flow-state metrics.

---

**Project:** CogniStream – Developer Flow-State & Cognitive Load Analytics

**Prepared By:** Pilyanam Pravallika Priyadarshini

**Documentation:** Week 1 – Day 2
