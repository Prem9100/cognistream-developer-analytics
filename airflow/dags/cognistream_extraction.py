from datetime import datetime, timedelta, timezone
from pathlib import Path
import json
import uuid

from airflow import DAG
from airflow.operators.python import PythonOperator


OUTPUT_DIR = Path("/opt/airflow/data/raw")

REQUIRED_FIELDS = {
    "event_id",
    "developer_id",
    "session_id",
    "event_type",
    "event_timestamp",
    "source",
    "duration_seconds",
    "metadata",
}


def extract_mock_event(source, event_type, description, duration_seconds):
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    event = {
        "event_id": str(uuid.uuid4()),
        "developer_id": "DEV001",
        "session_id": "SESSION001",
        "event_type": event_type,
        "event_timestamp": datetime.now(timezone.utc).isoformat(),
        "source": source,
        "duration_seconds": duration_seconds,
        "metadata": description,
    }

    output_file = OUTPUT_DIR / f"{source.lower()}_events.json"

    # Preserve previously extracted events.
    if output_file.exists():
        with output_file.open("r", encoding="utf-8") as file:
            existing_events = json.load(file)

        if not isinstance(existing_events, list):
            raise ValueError(f"Invalid JSON structure in {output_file}")
    else:
        existing_events = []

    existing_events.append(event)

    # Write to a temporary file before replacing the original.
    temp_file = output_file.with_suffix(".json.tmp")

    with temp_file.open("w", encoding="utf-8") as file:
        json.dump(existing_events, file, indent=4)

    temp_file.replace(output_file)

    print(
        f"Saved {source} event. "
        f"Total events in file: {len(existing_events)}"
    )


def validate_extracted_events():
    expected_sources = ["GITHUB", "SLACK", "IDE"]
    total_events = 0

    for source in expected_sources:
        input_file = OUTPUT_DIR / f"{source.lower()}_events.json"

        if not input_file.exists():
            raise FileNotFoundError(f"Missing file: {input_file}")

        with input_file.open("r", encoding="utf-8") as file:
            events = json.load(file)

        if not isinstance(events, list) or not events:
            raise ValueError(f"No valid events found in {input_file}")

        for event in events:
            missing_fields = REQUIRED_FIELDS - set(event.keys())

            if missing_fields:
                raise ValueError(
                    f"Missing fields in {input_file}: {missing_fields}"
                )

            if event["source"] != source:
                raise ValueError(f"Incorrect source in {input_file}")

            if event["duration_seconds"] < 0:
                raise ValueError(f"Invalid duration in {input_file}")

        total_events += len(events)

        print(f"{source}: {len(events)} valid events")

    print(f"Extraction validation successful. Total events: {total_events}")


default_args = {
    "owner": "cognistream",
    "retries": 2,
    "retry_delay": timedelta(minutes=1),
}


with DAG(
    dag_id="cognistream_event_extraction",
    description="Reliable mock GitHub, Slack and IDE event extraction",
    default_args=default_args,
    start_date=datetime(2026, 12, 15, tzinfo=timezone.utc),
    schedule="@daily",
    catchup=False,
    max_active_runs=1,
    tags=["cognistream", "event-extraction"],
) as dag:

    github_extraction = PythonOperator(
        task_id="extract_github_events",
        python_callable=extract_mock_event,
        op_kwargs={
            "source": "GITHUB",
            "event_type": "commit",
            "description": "Mock GitHub commit event",
            "duration_seconds": 300,
        },
    )

    slack_extraction = PythonOperator(
        task_id="extract_slack_events",
        python_callable=extract_mock_event,
        op_kwargs={
            "source": "SLACK",
            "event_type": "interruption",
            "description": "Mock Slack notification interruption",
            "duration_seconds": 120,
        },
    )

    ide_extraction = PythonOperator(
        task_id="extract_ide_events",
        python_callable=extract_mock_event,
        op_kwargs={
            "source": "IDE",
            "event_type": "coding",
            "description": "Mock IDE coding session",
            "duration_seconds": 1800,
        },
    )

    validate_events = PythonOperator(
        task_id="validate_extracted_events",
        python_callable=validate_extracted_events,
    )

    [github_extraction, slack_extraction, ide_extraction] >> validate_events
