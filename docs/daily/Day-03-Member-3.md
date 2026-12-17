# CogniStream – Daily Development Documentation

**Date:** 17 December 2026  
**Week:** Week 1  
**Day:** Day 3

**Member:** Pilyanam Pravallika Priyadarshini  
**Role:** ClickHouse + SQL / Data Engineering  
**Branch:** member-3-clickhouse-sql

## 1. Daily Objective

Implement a Python-based ingestion pipeline to transfer cleaned developer activity events into ClickHouse.

## 2. Tasks Completed

- Restarted and verified the ClickHouse Docker container.
- Verified the existing cognistream database and developer_events table.
- Retrieved the cleaned JSON dataset from Member 2's branch.
- Developed processing/ingest_clickhouse.py.
- Implemented JSON input validation.
- Validated UUIDs, event sources, timestamps and durations.
- Implemented duplicate event ID checking.
- Implemented batch insertion using ClickHouse JSONEachRow format.
- Used Docker clickhouse-client for database communication.
- Successfully inserted 30 processed developer events.
- Verified the final database record count and event distribution.

## 3. Technologies Used

- ClickHouse 26.11.20.21
- Python 3.13
- Docker
- SQL
- JSON

## 4. Ingestion Results

| Metric | Result |
|---|---:|
| Existing records | 4 |
| Input events | 30 |
| Already existing input IDs | 0 |
| New events inserted | 30 |
| Final database records | 34 |

## 5. Events by Source

| Source | Total Events |
|---|---:|
| GITHUB | 12 |
| IDE | 11 |
| SLACK | 11 |
| Total | 34 |

## 6. Files Created

- processing/ingest_clickhouse.py
- data/processed/cleaned_developer_events.json

## 7. Database Details

Database: cognistream

Table: developer_events

Storage Engine: MergeTree

Partitioning: Monthly based on event_timestamp.

Sorting Key: developer_id, event_timestamp, event_id.

## 8. Day 3 Outcome

Successfully integrated the cleaned developer event dataset with ClickHouse. All 30 input events passed validation and were inserted into the existing database.

The database now contains 34 developer activity records, including the four previously stored sample records.

## 9. Next Steps

- Develop analytical SQL queries for developer activity.
- Support flow-state and context-switching analytics.
- Coordinate with Member 2 and Member 4 for dashboard integration.

---

**Project:** CogniStream – Developer Flow-State & Cognitive Load Analytics

**Prepared By:** Pilyanam Pravallika Priyadarshini

**Documentation:** Week 1 – Day 3
