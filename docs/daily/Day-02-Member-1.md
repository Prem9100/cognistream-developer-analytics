# Day 2 – Member 1: Team Lead and Apache Airflow

**Date:** 16 December 2026  
**Member:** Miriyala Prem Kumar  
**Role:** Team Lead + Apache Airflow + Integration  
**Branch:** member-1-teamlead-airflow

## Objectives
- Configure Airflow to access the project data directory.
- Create an Airflow DAG for mock developer event extraction.
- Execute and validate the extraction workflow.

## Work Completed

1. Updated Docker Compose configuration to mount the project data directory inside the Airflow container.
2. Started and verified Apache Airflow 3.1.5.
3. Created the DAG `cognistream_event_extraction`.
4. Implemented three PythonOperator tasks:
   - extract_github_events
   - extract_slack_events
   - extract_ide_events
5. Configured daily scheduling using `@daily`.
6. Unpaused the DAG and verified manual and scheduled execution.
7. Generated mock event JSON files for GitHub, Slack and IDE sources.

## Generated Files

- data/raw/github_events.json
- data/raw/slack_events.json
- data/raw/ide_events.json

## Common Event Fields

- event_id
- developer_id
- session_id
- event_type
- event_timestamp
- source
- duration_seconds
- metadata

## Validation Results

- Airflow DAG discovered successfully.
- Three extraction tasks completed successfully.
- Manual DAG run: Success.
- Scheduled DAG run: Success.
- Three JSON output files generated and inspected.

## Technologies Used

- Apache Airflow 3.1.5
- Docker Compose
- Python
- JSON
- PowerShell

## Outcome

Successfully implemented and tested the initial Airflow orchestration workflow for collecting mock GitHub, Slack and IDE developer activity events.

## Next Steps

- Coordinate the common event schema with Members 2 and 3.
- Integrate the extraction workflow with the data-processing pipeline.
- Extend mock event extraction with additional developer activity records.
