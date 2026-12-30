from datetime import datetime, timedelta, timezone
from pathlib import Path
import json
import logging
import re
import uuid
import sys
import subprocess

from airflow import DAG
from airflow.operators.python import PythonOperator
DAG_DIR = Path(__file__).resolve().parent
if str(DAG_DIR) not in sys.path:
    sys.path.insert(0, str(DAG_DIR))

from cognistream_quality import validate_consolidated_dataset


logger = logging.getLogger("cognistream.pipeline")

OUTPUT_DIR = Path("/opt/airflow/data/raw")

def run_polars_airflow_processing():
    """Run the Polars processor on consolidated Airflow events."""
    processor = Path("/opt/airflow/processing/process_airflow_events.py")

    if not processor.exists():
        raise FileNotFoundError(f"Polars processor not found: {processor}")

    subprocess.run(
        [sys.executable, str(processor)],
        cwd="/opt/airflow",
        check=True,
    )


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

ALLOWED_EVENTS = {
    "GITHUB": {"commit"},
    "SLACK": {"interruption"},
    "IDE": {"coding"},
}


def log_task_failure(context):
    task_instance = context.get("task_instance")
    exception = context.get("exception")

    task_id = task_instance.task_id if task_instance else "unknown"
    run_id = context.get("run_id", "unknown")

    if exception:
        logger.error(
            "CogniStream task failed | task_id=%s | run_id=%s | error=%s",
            task_id,
            run_id,
            exception,
            exc_info=(
                type(exception),
                exception,
                exception.__traceback__,
            ),
        )
    else:
        logger.error(
            "CogniStream task failed | task_id=%s | run_id=%s",
            task_id,
            run_id,
        )


def extract_mock_event(
    source,
    event_type,
    description,
    duration_seconds,
    **context,
):
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    run_id = context["run_id"]

    logger.info(
        "Starting extraction | source=%s | run_id=%s",
        source,
        run_id,
    )

    stable_id = uuid.uuid5(
        uuid.NAMESPACE_URL,
        f"cognistream:{run_id}:{source}",
    )

    event = {
        "event_id": str(stable_id),
        "developer_id": "DEV001",
        "session_id": "SESSION001",
        "event_type": event_type,
        "event_timestamp": datetime.now(timezone.utc).isoformat(),
        "source": source,
        "duration_seconds": duration_seconds,
        "metadata": description,
    }

    output_file = OUTPUT_DIR / f"{source.lower()}_events.json"

    if output_file.exists():
        with output_file.open("r", encoding="utf-8") as file:
            existing_events = json.load(file)

        if not isinstance(existing_events, list):
            raise ValueError(f"Invalid JSON structure: {output_file}")
    else:
        existing_events = []

    existing_ids = {
        item.get("event_id")
        for item in existing_events
        if isinstance(item, dict)
    }

    if event["event_id"] in existing_ids:
        logger.warning(
            "Duplicate extraction skipped | source=%s | event_id=%s",
            source,
            event["event_id"],
        )
        return

    existing_events.append(event)

    temp_file = output_file.with_suffix(".json.tmp")

    with temp_file.open("w", encoding="utf-8") as file:
        json.dump(existing_events, file, indent=4)

    temp_file.replace(output_file)

    logger.info(
        "Extraction successful | source=%s | total_events=%s | output=%s",
        source,
        len(existing_events),
        output_file,
    )


def validate_extracted_events():
    logger.info("Starting event validation")

    total_events = 0
    all_event_ids = set()
    source_counts = {}

    for source, allowed_types in ALLOWED_EVENTS.items():
        input_file = OUTPUT_DIR / f"{source.lower()}_events.json"

        if not input_file.exists():
            raise FileNotFoundError(f"Missing file: {input_file}")

        with input_file.open("r", encoding="utf-8") as file:
            events = json.load(file)

        if not isinstance(events, list) or not events:
            raise ValueError(f"No valid events found in {input_file}")

        for event in events:
            if not isinstance(event, dict):
                raise ValueError(f"Invalid event object in {input_file}")

            missing_fields = REQUIRED_FIELDS - set(event.keys())

            if missing_fields:
                raise ValueError(
                    f"Missing fields in {input_file}: {missing_fields}"
                )

            if event["source"] != source:
                raise ValueError(f"Incorrect source in {input_file}")

            if event["event_type"] not in allowed_types:
                raise ValueError(f"Invalid event type in {input_file}")

            if not isinstance(event["duration_seconds"], int):
                raise ValueError(
                    f"Duration must be an integer in {input_file}"
                )

            if event["duration_seconds"] < 0:
                raise ValueError(f"Negative duration in {input_file}")

            try:
                parsed_id = uuid.UUID(event["event_id"])
            except (ValueError, TypeError, AttributeError):
                raise ValueError(f"Invalid event ID in {input_file}")

            if str(parsed_id) in all_event_ids:
                raise ValueError(f"Duplicate event ID: {parsed_id}")

            all_event_ids.add(str(parsed_id))

            try:
                timestamp = datetime.fromisoformat(
                    event["event_timestamp"]
                )
            except (ValueError, TypeError):
                raise ValueError(f"Invalid timestamp in {input_file}")

            if timestamp.tzinfo is None:
                raise ValueError(
                    f"Timestamp must include timezone in {input_file}"
                )

        source_counts[source] = len(events)
        total_events += len(events)

        logger.info(
            "Source validation successful | source=%s | events=%s",
            source,
            len(events),
        )

    logger.info(
        "Validation completed | total_events=%s | unique_ids=%s | sources=%s",
        total_events,
        len(all_event_ids),
        source_counts,
    )


def consolidate_extracted_events():
    logger.info("Starting event consolidation")

    all_events = []
    all_event_ids = set()

    for source in ALLOWED_EVENTS:
        input_file = OUTPUT_DIR / f"{source.lower()}_events.json"

        if not input_file.exists():
            raise FileNotFoundError(f"Missing file: {input_file}")

        with input_file.open("r", encoding="utf-8") as file:
            events = json.load(file)

        if not isinstance(events, list):
            raise ValueError(f"Invalid JSON structure: {input_file}")

        for event in events:
            if not isinstance(event, dict):
                raise ValueError(f"Invalid event object in {input_file}")

            missing_fields = REQUIRED_FIELDS - set(event.keys())

            if missing_fields:
                raise ValueError(
                    f"Missing fields in {input_file}: {missing_fields}"
                )

            event_id = event["event_id"]

            if event_id in all_event_ids:
                raise ValueError(
                    f"Duplicate event ID during consolidation: {event_id}"
                )

            all_event_ids.add(event_id)
            all_events.append(event)

    all_events.sort(
        key=lambda event: datetime.fromisoformat(
            event["event_timestamp"]
        )
    )

    output_file = OUTPUT_DIR / "all_developer_events.json"
    temp_file = OUTPUT_DIR / "all_developer_events.json.tmp"

    with temp_file.open("w", encoding="utf-8") as file:
        json.dump(all_events, file, indent=4)

    temp_file.replace(output_file)

    logger.info(
        "Consolidation successful | total_events=%s | unique_ids=%s | output=%s",
        len(all_events),
        len(all_event_ids),
        output_file,
    )


def generate_pipeline_report(**context):
    run_id = context["run_id"]

    logger.info(
        "Generating pipeline run report | run_id=%s",
        run_id,
    )

    source_counts = {}
    all_events = []

    for source in ALLOWED_EVENTS:
        input_file = OUTPUT_DIR / f"{source.lower()}_events.json"

        if not input_file.exists():
            raise FileNotFoundError(f"Missing source file: {input_file}")

        with input_file.open("r", encoding="utf-8") as file:
            events = json.load(file)

        source_counts[source] = len(events)
        all_events.extend(events)

    consolidated_file = OUTPUT_DIR / "all_developer_events.json"

    if not consolidated_file.exists():
        raise FileNotFoundError(
            f"Missing consolidated file: {consolidated_file}"
        )

    with consolidated_file.open("r", encoding="utf-8") as file:
        consolidated_events = json.load(file)

    unique_ids = {
        event["event_id"]
        for event in consolidated_events
    }

    if len(unique_ids) != len(consolidated_events):
        raise ValueError("Duplicate IDs found in consolidated report data")

    report = {
        "project": "CogniStream",
        "run_id": run_id,
        "report_generated_at": datetime.now(timezone.utc).isoformat(),
        "status": "SUCCESS",
        "source_event_counts": source_counts,
        "total_events": len(consolidated_events),
        "unique_event_ids": len(unique_ids),
        "duplicate_event_ids": (
            len(consolidated_events) - len(unique_ids)
        ),
        "consolidated_output": str(consolidated_file),
        "consolidated_file_exists": consolidated_file.exists(),
    }

    report_dir = OUTPUT_DIR / "pipeline_reports"
    report_dir.mkdir(parents=True, exist_ok=True)

    safe_run_id = re.sub(r"[^A-Za-z0-9_.-]", "_", run_id)
    report_file = report_dir / f"pipeline_report_{safe_run_id}.json"
    temp_file = report_file.with_suffix(".json.tmp")

    with temp_file.open("w", encoding="utf-8") as file:
        json.dump(report, file, indent=4)

    temp_file.replace(report_file)

    logger.info(
        "Pipeline report generated | events=%s | unique_ids=%s | report=%s",
        report["total_events"],
        report["unique_event_ids"],
        report_file,
    )


def generate_pipeline_audit_report(**context):
    """Generate a truthful pipeline audit at audit-task execution time."""

    dag_run = context["dag_run"]
    dag = context["dag"]
    current_ti = context["ti"]
    run_id = context["run_id"]

    dataset_file = OUTPUT_DIR / "all_developer_events.json"

    if not dataset_file.exists():
        raise FileNotFoundError(f"Missing consolidated dataset: {dataset_file}")

    with dataset_file.open("r", encoding="utf-8") as file:
        events = json.load(file)

    if not isinstance(events, list):
        raise ValueError("Consolidated dataset must contain a JSON list")

    source_counts = {source: 0 for source in ALLOWED_EVENTS}

    for event in events:
        source = event.get("source")
        if source in source_counts:
            source_counts[source] += 1

    task_records = []

    for task in dag.tasks:
        is_current_task = task.task_id == current_ti.task_id

        task_records.append({
            "task_id": task.task_id,
            "operator": task.operator_name,
            "state_at_generation": (
                "RUNNING" if is_current_task
                else "SUCCESS_CONFIRMED_BY_DEPENDENCY"
            ),
            "state_basis": (
                "Current audit task execution"
                if is_current_task
                else "Audit task started after successful upstream dependencies"
            ),
            "start_time": (
                current_ti.start_date.isoformat()
                if is_current_task and current_ti.start_date
                else None
            ),
            "end_time": None,
            "duration_seconds": None,
            "upstream_task_ids": sorted(task.upstream_task_ids)
        })

    audit_report = {
        "project": "CogniStream",
        "dag_id": dag_run.dag_id,
        "run_id": run_id,
        "logical_date": (
            dag_run.logical_date.isoformat()
            if dag_run.logical_date else None
        ),
        "dag_start_time": (
            dag_run.start_date.isoformat()
            if dag_run.start_date else None
        ),
        "audit_generated_at": datetime.now(timezone.utc).isoformat(),
        "execution_status_at_generation": "IN_PROGRESS",
        "status_note": (
            "The final DAG status is not available while this audit task is running."
        ),
        "task_count": len(task_records),
        "total_events": len(events),
        "source_event_counts": source_counts,
        "tasks": task_records
    }

    report_dir = OUTPUT_DIR / "pipeline_reports"
    report_dir.mkdir(parents=True, exist_ok=True)

    safe_run_id = re.sub(r"[^A-Za-z0-9_.-]", "_", run_id)
    report_file = report_dir / f"execution_audit_{safe_run_id}.json"
    temp_file = report_file.with_suffix(".json.tmp")

    with temp_file.open("w", encoding="utf-8") as file:
        json.dump(audit_report, file, indent=4)

    temp_file.replace(report_file)

    logger.info(
        "Pipeline execution audit generated | tasks=%s | events=%s | report=%s",
        len(task_records),
        len(events),
        report_file
    )

    return audit_report


def record_task_execution(context, execution_state):
    """Record an individual task execution using Airflow runtime context."""

    ti = context.get("ti")
    run_id = context.get("run_id")

    if ti is None or not run_id:
        logger.error("Task execution record skipped: missing task instance or run_id")
        return

    task_start = ti.start_date
    task_end = ti.end_date

    duration = None
    if task_start and task_end:
        duration = round((task_end - task_start).total_seconds(), 2)

    record = {
        "task_id": ti.task_id,
        "operator": ti.task.__class__.__name__,
        "state_at_generation": execution_state,
        "state_basis": "Airflow runtime task callback",
        "start_time": task_start.isoformat() if task_start else None,
        "end_time": task_end.isoformat() if task_end else None,
        "duration_seconds": duration,
        "try_number": ti.try_number,
        "max_tries": ti.max_tries,
    }

    safe_run_id = re.sub(r"[^A-Za-z0-9_.-]", "_", run_id)
    safe_task_id = re.sub(r"[^A-Za-z0-9_.-]", "_", ti.task_id)

    record_dir = (
        OUTPUT_DIR / "pipeline_reports"
        / "task_execution_records" / safe_run_id
    )
    record_dir.mkdir(parents=True, exist_ok=True)

    record_file = record_dir / f"{safe_task_id}.json"
    temp_file = record_file.with_suffix(".json.tmp")

    with temp_file.open("w", encoding="utf-8") as file:
        json.dump(record, file, indent=4)

    temp_file.replace(record_file)

    logger.info(
        "Task execution recorded | task_id=%s | state=%s | duration=%s",
        ti.task_id,
        execution_state,
        duration,
    )


def record_task_success(context):
    """Record successful task execution."""
    record_task_execution(context, "SUCCESS")


def record_task_failure(context):
    """Record failed task execution and preserve failure logging."""
    record_task_execution(context, "FAILED")
    log_task_failure(context)


def finalize_pipeline_audit(context, final_status):
    """Finalize the audit using task execution records."""

    run_id = context.get("run_id")
    dag = context.get("dag")

    if not run_id or dag is None:
        logger.error("Cannot finalize audit: DAG or run_id is missing")
        return

    safe_run_id = re.sub(r"[^A-Za-z0-9_.-]", "_", run_id)

    report_dir = OUTPUT_DIR / "pipeline_reports"

    report_file = (
        report_dir / f"execution_audit_{safe_run_id}.json"
    )

    if not report_file.exists():
        logger.error("Execution audit file not found: %s", report_file)
        return

    with report_file.open("r", encoding="utf-8") as file:
        audit_report = json.load(file)

    record_dir = (
        report_dir / "task_execution_records" / safe_run_id
    )

    execution_records = {}

    if record_dir.exists():
        for record_file in record_dir.glob("*.json"):
            if record_file.name.endswith(".json.tmp"):
                continue

            with record_file.open("r", encoding="utf-8") as file:
                record = json.load(file)

            execution_records[record["task_id"]] = record

    updated_tasks = []

    for existing_task in audit_report.get("tasks", []):
        task_record = existing_task.copy()
        actual_record = execution_records.get(
            task_record.get("task_id")
        )

        if actual_record:
            task_record.update(actual_record)

        updated_tasks.append(task_record)

    audit_report["tasks"] = updated_tasks
    audit_report["execution_status_at_generation"] = final_status
    audit_report["final_execution_status"] = final_status

    audit_report["status_note"] = (
        "Final DAG status and available task execution details "
        "recorded using Airflow runtime callbacks."
    )

    completed_task_ends = [
        record["end_time"]
        for record in execution_records.values()
        if record.get("end_time")
    ]

    dag_end_time = None

    if completed_task_ends:
        dag_end_time = max(
            datetime.fromisoformat(value)
            for value in completed_task_ends
        )

    dag_start_time = audit_report.get("dag_start_time")

    duration_seconds = None

    if dag_start_time and dag_end_time:
        start = datetime.fromisoformat(dag_start_time)
        duration_seconds = round(
            (dag_end_time - start).total_seconds(), 2
        )

    audit_report["dag_end_time"] = (
        dag_end_time.isoformat() if dag_end_time else None
    )

    audit_report["total_duration_seconds"] = duration_seconds
    audit_report["audit_finalized_at"] = datetime.now(
        timezone.utc
    ).isoformat()

    audit_report["recorded_task_count"] = len(execution_records)

    temp_file = report_file.with_suffix(".json.tmp")

    with temp_file.open("w", encoding="utf-8") as file:
        json.dump(audit_report, file, indent=4)

    temp_file.replace(report_file)

    logger.info(
        "Pipeline audit finalized | run_id=%s | status=%s "
        "| duration=%s | recorded_tasks=%s",
        run_id,
        final_status,
        duration_seconds,
        len(execution_records),
    )


def finalize_pipeline_success(context):
    finalize_pipeline_audit(context, "SUCCESS")


def finalize_pipeline_failure(context):
    finalize_pipeline_audit(context, "FAILED")


default_args = {
    "owner": "cognistream",
    "retries": 2,
    "retry_delay": timedelta(minutes=1),
    "on_success_callback": record_task_success,
    "on_failure_callback": record_task_failure,
}

with DAG(
    dag_id="cognistream_event_extraction",
    description="Monitored developer event extraction, validation and consolidation",
    default_args=default_args,
    start_date=datetime(2026, 12, 15, tzinfo=timezone.utc),
    schedule="@daily",
    catchup=False,
    max_active_runs=1,
    on_success_callback=finalize_pipeline_success,
    on_failure_callback=finalize_pipeline_failure,
    tags=[
        "cognistream",
        "event-extraction",
        "data-validation",
        "data-consolidation",
        "monitoring",
    ],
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

    consolidate_events = PythonOperator(
        task_id="consolidate_extracted_events",
        python_callable=consolidate_extracted_events,
    )

    quality_validation = PythonOperator(
        task_id="validate_consolidated_quality",
        python_callable=validate_consolidated_dataset,
        op_kwargs={
            "output_dir": OUTPUT_DIR,
            "run_id": "{{ run_id }}",
        },
    )


    polars_processing = PythonOperator(
        task_id="process_events_with_polars",
        python_callable=run_polars_airflow_processing,
    )
    pipeline_audit = PythonOperator(
        task_id="generate_pipeline_audit_report",
        python_callable=generate_pipeline_audit_report,
    )
    pipeline_report = PythonOperator(
        task_id="generate_pipeline_report",
        python_callable=generate_pipeline_report,
    )

    [github_extraction, slack_extraction, ide_extraction] >> validate_events
    validate_events >> consolidate_events >> quality_validation >> polars_processing >> pipeline_report
    pipeline_report >> pipeline_audit

