# Day 12 – Member 2: Python and Polars Validation

**Date:** 29 December 2026
**Member:** Mavuri Deepika Sai Sravanti
**Module:** Python and Polars Analytics

## 1. Objectives

- Validate the Python weekly productivity analytics.
- Compare Python results with ClickHouse weekly analytics.
- Verify event counts and durations for overlapping dates.
- Identify the causes of differences between the two outputs.

## 2. Environment

- Python: 3.13.7
- Polars: 2.2.0

## 3. Unit Test Results

Executed:

`python -m unittest discover -s processing/tests -v`

Result:
- Total tests: 41
- Passed: 41
- Failed: 0

All five weekly productivity trend tests passed.

## 4. Dataset Comparison

Python cleaned dataset:
- Total events: 15
- Developers: 1 (DEV001)
- Event types: coding, commit, interruption
- Date coverage: 16–22 December 2026

ClickHouse raw dataset:
- Total events: 52
- Developers: 5
- Coding events: 11
- Commit events: 12
- Interruption events: 12
- Date coverage: 9–21 December 2026

The datasets have different developer and date coverage.

## 5. Overlapping Event Validation

Compared DEV001 event counts and durations for 16 and 17 December.

| Date | Event | Python count | ClickHouse count | Duration |
|---|---|---:|---:|---:|
| 16 Dec | Coding | 1 | 1 | 1800 sec |
| 16 Dec | Commit | 1 | 1 | 300 sec |
| 16 Dec | Interruption | 1 | 1 | 120 sec |
| 17 Dec | Coding | 2 | 2 | 3600 sec |
| 17 Dec | Commit | 2 | 2 | 600 sec |
| 17 Dec | Interruption | 2 | 2 | 240 sec |

All compared event counts and durations matched.

## 6. Difference Analysis

The ClickHouse dataset contains additional DEV001 records on 15 December:
- Coding: 1 event, 1800 seconds.
- Interruption: 2 events, 174 seconds.

These records are absent from the Python cleaned dataset.

The Python dataset also contains records on 22 December, while the inspected ClickHouse raw dataset ends on 21 December.

Therefore, the weekly output differences are explained at least in part by different input-data coverage. Full weekly numerical parity has not yet been established.

## 7. Conclusion

- Python weekly analytics unit tests: PASSED (41/41).
- Overlapping raw event comparison: PASSED for 16 and 17 December.
- Python and ClickHouse input datasets: NOT IDENTICAL.
- Weekly output parity: NOT YET VERIFIED.

No changes were made to the analytics implementation because the investigation did not demonstrate a calculation defect.

## 8. Next Steps

- Align the input datasets between Python and ClickHouse.
- Re-run both weekly analytics pipelines using the same records.
- Compare weekly metrics and week-over-week changes.
- Validate numerical parity after data alignment.
