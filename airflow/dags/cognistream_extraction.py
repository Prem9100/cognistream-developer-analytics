from datetime import datetime, timezone
from pathlib import Path
import json
import uuid

from airflow import DAG
from airflow.operators.python import PythonOperator


OUTPUT_DIR = Path("/opt/airflow/data/raw")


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
        "metadata": description
    }

    output_file = OUTPUT_DIR / f"{source.lower()}_events.json"

    with output_file.open("w", encoding="utf-8") as file:
        json.dump([event], file, indent=4)

    print(f"Saved {source} event to {output_file}")


with DAG(
    dag_id="cognistream_event_extraction",
    description="Extract mock GitHub, Slack and IDE developer events",
    start_date=datetime(2026, 12, 15, tzinfo=timezone.utc),
    schedule="@daily",
    catchup=False,
    tags=["cognistream", "event-extraction"]
) as dag:

    github_extraction = PythonOperator(
        task_id="extract_github_events",
        python_callable=extract_mock_event,
        op_kwargs={
            "source": "GITHUB",
            "event_type": "commit",
            "description": "Mock GitHub commit event",
            "duration_seconds": 300
        }
    )

    slack_extraction = PythonOperator(
        task_id="extract_slack_events",
        python_callable=extract_mock_event,
        op_kwargs={
            "source": "SLACK",
            "event_type": "interruption",
            "description": "Mock Slack notification interruption",
            "duration_seconds": 120
        }
    )

    ide_extraction = PythonOperator(
        task_id="extract_ide_events",
        python_callable=extract_mock_event,
        op_kwargs={
            "source": "IDE",
            "event_type": "coding",
            "description": "Mock IDE coding session",
            "duration_seconds": 1800
        }
    )

    [github_extraction, slack_extraction, ide_extraction]
