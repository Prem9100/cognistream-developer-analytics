# Day 2 – Member 2: Python and Polars

**Date:** 16 December 2026
**Member:** Mavuri Deepika Sai Sravanti
**Role:** Python + Polars / Data Processing
**Branch:** member-2-python-polars

## Objectives
- Define a common developer event structure.
- Generate mock developer activity events.
- Validate JSON records using Polars.

## Work Completed

1. Verified Python 3.13.7 environment.
2. Verified Polars 2.2.0, Pandas 3.1.2 and Faker 40.69.0.
3. Created the common developer event schema documentation.
4. Implemented a Faker-based mock event generator.
5. Generated 30 developer activity events.
6. Implemented JSON validation using Polars.

## Generated Data

File: data/raw/mock_developer_events.json

Total records: 30
Total columns: 8

Event sources:
- GITHUB: 11
- IDE: 9
- SLACK: 10

Event types:
- coding: 3
- commit: 6
- context_switch: 6
- interruption: 5
- message: 5
- pull_request: 5

## Validation Results

- Required columns present.
- Missing values: 0.
- Duplicate event IDs: 0.
- Invalid negative durations: 0.
- Total records validated: 30.
- Polars validation: Successful.

## Technologies Used

- Python 3.13.7
- Polars 2.2.0
- Pandas 3.1.2
- Faker 40.69.0
- JSON

## Outcome

Successfully generated and validated mock developer activity data using Python and Polars. The generated records follow the common eight-field developer event structure.

## Next Steps

- Extend data cleaning and transformation using Polars.
- Prepare processed event datasets.
- Coordinate event schema compatibility with ClickHouse.
