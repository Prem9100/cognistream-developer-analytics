"""Consolidated dataset quality checks for CogniStream Airflow."""

from datetime import datetime
from pathlib import Path
import json
import uuid


REQUIRED_FIELDS = {
    "event_id", "developer_id", "session_id", "event_type",
    "event_timestamp", "source", "duration_seconds", "metadata"
}

ALLOWED_EVENTS = {
    "GITHUB": {"commit"},
    "SLACK": {"interruption"},
    "IDE": {"coding"}
}


def validate_consolidated_dataset(output_dir, run_id):
    output_dir = Path(output_dir)
    input_file = output_dir / "all_developer_events.json"

    if not input_file.exists():
        raise FileNotFoundError(f"Missing consolidated dataset: {input_file}")

    with input_file.open("r", encoding="utf-8") as file:
        events = json.load(file)

    if not isinstance(events, list) or not events:
        raise ValueError("Consolidated dataset must be a non-empty JSON list")

    event_ids = set()
    source_counts = {source: 0 for source in ALLOWED_EVENTS}
    errors = []

    for index, event in enumerate(events):
        location = f"event index {index}"

        if not isinstance(event, dict):
            errors.append(f"{location}: event must be a JSON object")
            continue

        missing = REQUIRED_FIELDS - set(event)
        if missing:
            errors.append(f"{location}: missing fields {sorted(missing)}")
            continue

        for field in ("developer_id", "session_id", "event_type", "source"):
            if not isinstance(event[field], str) or not event[field].strip():
                errors.append(f"{location}: {field} must be a non-empty string")

        try:
            parsed_id = uuid.UUID(event["event_id"])
            normalized_id = str(parsed_id)
            if normalized_id in event_ids:
                errors.append(f"{location}: duplicate event_id {normalized_id}")
            event_ids.add(normalized_id)
        except (ValueError, TypeError, AttributeError):
            errors.append(f"{location}: invalid event_id")

        source = event["source"]
        event_type = event["event_type"]

        if not isinstance(source, str) or source not in ALLOWED_EVENTS:
            errors.append(f"{location}: unsupported source {source!r}")
        else:
            source_counts[source] += 1
            if not isinstance(event_type, str) or event_type not in ALLOWED_EVENTS[source]:
                errors.append(
                    f"{location}: invalid event_type {event_type!r} for source {source}"
                )

        duration = event["duration_seconds"]
        if isinstance(duration, bool) or not isinstance(duration, int) or duration < 0:
            errors.append(f"{location}: duration_seconds must be a non-negative integer")

        try:
            timestamp = datetime.fromisoformat(event["event_timestamp"])
            if timestamp.tzinfo is None or timestamp.utcoffset() is None:
                errors.append(f"{location}: timestamp must include a timezone")
        except (ValueError, TypeError):
            errors.append(f"{location}: invalid event_timestamp")

        if not isinstance(event["metadata"], str):
            errors.append(f"{location}: metadata must be a string")

    checks = {
        "required_fields": not any("missing fields" in error for error in errors),
        "event_ids": not any("event_id" in error for error in errors),
        "sources_and_event_types": not any(
            "source" in error or "event_type" in error for error in errors
        ),
        "timestamps": not any("timestamp" in error for error in errors),
        "durations": not any("duration_seconds" in error for error in errors),
        "metadata": not any("metadata" in error for error in errors)
    }

    report = {
        "project": "CogniStream",
        "run_id": run_id,
        "dataset": str(input_file),
        "status": "FAILED" if errors else "SUCCESS",
        "total_events": len(events),
        "unique_event_ids": len(event_ids),
        "duplicate_event_ids": len(events) - len(event_ids),
        "source_event_counts": source_counts,
        "checks": checks,
        "errors": errors
    }

    report_dir = output_dir / "pipeline_reports"
    report_dir.mkdir(parents=True, exist_ok=True)

    safe_run_id = "".join(
        char if char.isalnum() or char in "_.-" else "_"
        for char in run_id
    )

    report_file = report_dir / f"data_quality_{safe_run_id}.json"
    temp_file = report_file.with_suffix(".json.tmp")

    with temp_file.open("w", encoding="utf-8") as file:
        json.dump(report, file, indent=4)

    temp_file.replace(report_file)

    if errors:
        raise ValueError(
            f"Data-quality validation failed with {len(errors)} errors. "
            f"Report: {report_file}"
        )

    return report
