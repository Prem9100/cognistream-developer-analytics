# Day 5 – Member 3: ClickHouse Integration and Validation

**Project:** CogniStream – Developer Flow-State & Cognitive Load Analytics  
**Member:** Pilyanam Pravallika Priyadarshini  
**Role:** ClickHouse + SQL / Data Engineering  
**Date:** 18 December 2026

## Objectives
- Integrate the cleaned developer event dataset with ClickHouse.
- Execute the ingestion pipeline.
- Prevent duplicate event insertion.
- Verify database integrity and analytical views.

## Implementation

Used the existing ingestion script:

`processing/ingest_clickhouse.py`

The script:
- Loads cleaned developer events from JSON.
- Validates required fields and event IDs.
- Checks existing event IDs in ClickHouse.
- Inserts only new events.
- Verifies the final database record count.

## Ingestion Test Results

- Input events loaded: 30
- Input validation: Successful
- Already existing events: 30
- New events inserted: 0
- Total ClickHouse records: 34
- Ingestion process: Successful

## Database Integrity Verification

| Metric | Result |
|---|---:|
| Total events | 34 |
| Unique event IDs | 34 |
| Duplicate events | 0 |
| GitHub events | 12 |
| IDE events | 11 |
| Slack events | 11 |
| Developers analyzed | 5 |

## Idempotency Testing

Executed the ingestion script when the same 30 events were already present.

The script detected all 30 existing records and inserted zero new records. This verified duplicate prevention.

## Analytical Verification

Verified the `developer_productivity_summary` view.

Five developers were successfully included in the analytical results.

## Outcome

The ClickHouse ingestion pipeline and advanced analytical views were successfully tested. Database integrity was maintained, and duplicate event insertion was prevented.

## Day 5 Status

Completed successfully.

## Week 1 Status

Member 3 successfully completed the Week 1 ClickHouse and SQL tasks.
