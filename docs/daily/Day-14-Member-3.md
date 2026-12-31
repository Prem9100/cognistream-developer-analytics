# Day 14 – Member 3: ClickHouse and SQL Analytics

**Team Member:** Pilyanam Pravallika Priyadarshini  
**Role:** ClickHouse and SQL Developer  
**Date:** 31 December 2026

## Objective
Implement automated data-quality checks to validate raw developer events and analytical views in ClickHouse.

## Work Completed
- Created `clickhouse/queries/analytics_quality_checks.sql`.
- Validated duplicate event IDs.
- Checked blank required identifiers.
- Validated supported event sources.
- Checked session-level focus ratios.
- Checked developer-level focus ratios.
- Validated daily and weekly focus ratios.
- Compared raw coding event counts against daily analytics.

## Validation Results

| Check | Result | Status |
|---|---:|---|
| Duplicate event IDs | 0 | PASS |
| Blank required identifiers | 0 | PASS |
| Invalid event sources | 0 | PASS |
| Invalid session focus ratios | 0 | PASS |
| Invalid developer focus ratios | 0 | PASS |
| Invalid daily focus ratios | 0 | PASS |
| Invalid weekly focus ratios | 0 | PASS |
| Raw vs daily coding events | 11 vs 11 | PASS |

## Outcome
All eight quality checks passed successfully. No duplicate event IDs, blank required identifiers, invalid event sources, or invalid focus ratios were detected. Raw coding event counts matched the daily analytics count.

## Files Added
- `clickhouse/queries/analytics_quality_checks.sql`
- `docs/daily/Day-14-Member-3.md`

## Conclusion
Completed automated ClickHouse analytics quality validation for Day 14. The checks confirm consistency between raw developer events and the daily productivity analytics.
