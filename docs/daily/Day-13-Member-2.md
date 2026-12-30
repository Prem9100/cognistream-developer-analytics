# Day 13 – Member 2: Python and Polars Data Validation

**Project:** CogniStream – Developer Flow-State & Cognitive Load Analytics
**Member:** Mavuri Deepika Sai Sravanti
**Role:** Python + Polars
**Date:** 30 December 2026
**Branch:** member-2-python-polars

## 1. Objectives

- Validate Airflow-generated developer event data.
- Verify Polars cleaning and aggregation output consistency.
- Check duplicate records, required fields, timestamps and event durations.
- Execute the existing Python processing test suite.

## 2. Existing Test Suite Validation

Executed:

`python -m pytest processing/tests -v`

Results:

| Test category | Result |
|---|---:|
| Airflow event processing | Passed |
| Developer analytics | Passed |
| Flow metrics | Passed |
| Cognitive-load classification | Passed |
| Weekly productivity trends | Passed |
| Total tests | 41 passed |
| Failed tests | 0 |

## 3. Airflow Dataset Validation

Compared the raw consolidated dataset with the generated cleaned dataset.

| Metric | Result |
|---|---:|
| Raw events | 18 |
| Cleaned events | 18 |
| Duplicate IDs in raw | 0 |
| Duplicate IDs in cleaned | 0 |
| Unique developers | 1 |
| Total duration | 13,320 seconds |

### Events by source

| Source | Event type | Count | Total duration |
|---|---|---:|---:|
| GITHUB | commit | 6 | 1,800 sec |
| IDE | coding | 6 | 10,800 sec |
| SLACK | interruption | 6 | 720 sec |

## 4. Activity Summary Consistency

Recomputed the developer activity summary from the cleaned JSON using Polars and compared it with the saved CSV.

| Developer | Source | Events | Total duration | Average duration |
|---|---|---:|---:|---:|
| DEV001 | GITHUB | 6 | 1,800 sec | 300 sec |
| DEV001 | IDE | 6 | 10,800 sec | 1,800 sec |
| DEV001 | SLACK | 6 | 720 sec | 120 sec |

**Result:** PASS – Recomputed summary matched the saved activity-summary CSV.

## 5. Data Integrity Validation

| Validation | Result |
|---|---|
| All raw event IDs retained | PASS |
| No duplicate cleaned IDs | PASS |
| Required columns present | PASS |
| No empty required text fields | PASS |
| No negative durations | PASS |
| Valid source and event types | PASS |
| Chronological event order | PASS |

Date coverage: 16 December 2026 to 30 December 2026.

## 6. Generated Output Files

- `data/processed/airflow_cleaned_developer_events.json`
- `data/processed/airflow_developer_activity_summary.csv`

Both generated outputs were validated without modifying the existing processor implementation.

## 7. Conclusion

Successfully validated the existing Python and Polars processing implementation against the latest Airflow-generated event dataset.

All 41 automated tests passed. All seven additional data-integrity checks passed, and the independently recomputed activity summary matched the saved CSV.

**Day 13 – Member 2: Completed.**