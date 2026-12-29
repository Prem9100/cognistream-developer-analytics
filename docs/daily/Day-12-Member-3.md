# Day 12 – Member 3: ClickHouse SQL Validation

**Date:** 29 December 2026
**Member:** Pilyanam Pravallika Priyadarshini
**Module:** ClickHouse and SQL Analytics

## 1. Objectives

- Validate daily and weekly productivity analytics.
- Check weekly aggregation consistency.
- Validate week-over-week calculations.
- Identify and correct missing previous-week detection.
- Verify the updated SQL view.

## 2. Weekly View Integrity

Validated `cognistream.developer_weekly_productivity_trends`.

Results:
- Weekly records: 10
- Developers: 5
- Unique developer-week combinations: 10
- Duplicate developer-week combinations: 0
- First week: 7 December 2026
- Last week: 21 December 2026

## 3. Weekly Aggregation Validation

Compared weekly metrics against aggregated daily productivity records.

Validated:
- Coding event totals
- Commit totals
- Coding duration
- Uninterrupted coding duration
- Focus ratio

The validation query returned zero mismatched rows.

## 4. Week-over-Week Validation

Validated:
- Coding-hours percentage change
- Commit-count percentage change
- Focus-ratio percentage-point change

Example DEV001 results:

| Week | Coding hours | Focus ratio | Coding change | Focus change |
|---|---:|---:|---:|---:|
| 7 Dec | 0.45 | 100% | NULL | NULL |
| 14 Dec | 1.51 | 92.56% | +235.56% | -7.44 |
| 21 Dec | 0.99 | 93.11% | -34.44% | +0.55 |

## 5. Issue Identified and Fixed

The original SQL used:

`isNotNull(p.previous_week_focus_ratio_percent)`

With ClickHouse's default LEFT JOIN behavior, missing previous-week values could appear as zero. This caused first-week focus-ratio changes to be incorrectly calculated.

Correction:
- Added `toUInt8(1) AS has_previous_week` to the previous-week CTE.
- Changed the focus-ratio comparison condition to `p.has_previous_week = 1`.
- First available weeks now return NULL for focus-ratio change.
- Subsequent weeks calculate the percentage-point difference correctly.

## 6. Validation Results

- Weekly view integrity: PASSED
- Duplicate developer-week check: PASSED
- Weekly aggregation consistency: PASSED
- Focus-ratio calculation: PASSED
- Previous-week detection: PASSED
- SQL execution: SUCCESS
- Git whitespace validation: PASSED

## 7. Conclusion

The ClickHouse weekly productivity analytics were validated successfully. The missing previous-week detection issue was corrected and verified using ClickHouse queries.

The updated SQL is committed to the Member3 branch.

## 8. Next Steps

- Continue monitoring weekly analytics.
- Align Python and ClickHouse input datasets for full numerical parity.
- Support integration with the React dashboard.
