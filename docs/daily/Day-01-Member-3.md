# CogniStream – Daily Development Documentation

**Date:** 15 December 2026
**Week:** Week 1
**Day:** Day 1

**Member Name:** Pilyanam Pravallika Priyadarshini
**Member Number:** Member 3
**Role:** ClickHouse + SQL / Data Engineering
**Branch:** member-3-clickhouse-sql

---

## 1. Daily Objective

Set up ClickHouse using Docker, create the CogniStream database and developer events table, and verify SQL operations.

## 2. Tasks Completed

- Switched to the Member 3 Git branch.
- Verified Docker installation.
- Downloaded and started the ClickHouse Docker container.
- Verified ClickHouse HTTP connectivity.
- Verified ClickHouse version and SQL client.
- Created the cognistream database.
- Created the developer_events table.
- Inserted four sample developer activity events.
- Executed SQL aggregation queries.
- Saved the SQL schema in the project repository.

## 3. Technologies Used

- Docker 29.9.2
- ClickHouse 26.11.20.21
- ClickHouse SQL
- PowerShell
- Git and GitHub

## 4. Database Implementation

Database: cognistream

Table: developer_events

Columns:
- event_id
- developer_id
- session_id
- event_type
- event_timestamp
- source
- duration_seconds
- metadata

Storage engine: MergeTree

Partitioning: Monthly partitioning using event_timestamp.

Sorting key: developer_id, event_timestamp, event_id.

## 5. Sample Data

Inserted four sample events:
- Two coding events.
- One interruption event.
- One context-switch event.

## 6. SQL Testing and Verification

| Test | Result |
|---|---|
| Docker container startup | Successful |
| HTTP ping | Ok. |
| ClickHouse version | 26.11.20.21 |
| Database creation | Successful |
| Table creation | Successful |
| Table structure inspection | Successful |
| Sample data insertion | Successful |
| Analytical aggregation | Successful |
| SQL schema file creation | Successful |

Analytical query results:

| Event Type | Count | Duration (seconds) |
|---|---:|---:|
| coding | 2 | 4200 |
| context_switch | 1 | 60 |
| interruption | 1 | 120 |

Total sample events: 4.

Total recorded duration: 4380 seconds.

## 7. Challenges and Solutions

PowerShell displayed a security warning when using curl because curl maps to Invoke-WebRequest.

Solution: Used Invoke-WebRequest with UseBasicParsing to verify the ClickHouse HTTP endpoint.

## 8. GitHub Activity

Branch: member-3-clickhouse-sql

Files prepared:
- clickhouse/schemas/developer_events.sql
- docs/daily/Day-01-Member-3.md

Commit and push: Pending confirmation.

## 9. Day 1 Outcome

Successfully configured ClickHouse, created the project database and developer events table, inserted sample records, and verified analytical SQL queries.

## 10. Next Working Day Plan

- Review the developer activity data model.
- Prepare additional analytical SQL queries.
- Coordinate with the Python processing member.
- Plan data ingestion into ClickHouse.

---

**Project:** CogniStream – Developer Flow-State & Cognitive Load Analytics

**Prepared By:** Pilyanam Pravallika Priyadarshini

**Documentation:** Week 1 – Day 1
