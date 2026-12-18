# Day 4 – Member 2: Advanced Developer Analytics

**Project:** CogniStream – Developer Flow-State & Cognitive Load Analytics  
**Member:** Mavuri Deepika Sai Sravanti  
**Role:** Python + Polars Data Processing  
**Date:** 18 December 2026

## Objectives
- Extend the existing cleaned event processing pipeline.
- Generate developer-wise productivity analytics using Polars.
- Analyze interruption patterns by hour.
- Compare event activity across IDE, GitHub and Slack.
- Add automated tests for analytics calculations.

## Implementation

Created `processing/analyze_events.py`.

The analytics module:
1. Loads cleaned developer event data.
2. Validates required columns and event durations.
3. Calculates total events and sessions per developer.
4. Calculates coding duration and coding event counts.
5. Calculates interruption and context-switch counts.
6. Calculates interruption rate percentages.
7. Groups interruptions by hour of day.
8. Generates source-wise activity summaries.

## Generated Reports

- `data/processed/developer_productivity_summary.csv`
- `data/processed/hourly_interruption_trends.csv`
- `data/processed/source_performance_summary.csv`

## Validation Results

- Total events analyzed: 30
- Unique developers: 5
- Sources: GITHUB, IDE, SLACK
- Interruption events: 5
- Coding events: 3
- Automated tests: 6 passed
- Test failures: 0

## Testing

Executed:

```powershell
python processing/analyze_events.py
python -m unittest discover -s processing/tests -v
```

All six analytics tests passed successfully.

## Outcome

Advanced developer productivity and interruption analytics were implemented using Polars. Three CSV reports were generated and the analytics logic was verified through automated tests.

## Day 4 Status

Completed successfully.
