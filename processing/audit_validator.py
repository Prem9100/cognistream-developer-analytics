import json
from pathlib import Path
from typing import Any


REQUIRED_AUDIT_FIELDS = {
    "project",
    "dag_id",
    "run_id",
    "execution_status_at_generation",
    "final_execution_status",
    "task_count",
    "recorded_task_count",
    "total_duration_seconds",
    "tasks",
}

REQUIRED_TASK_FIELDS = {
    "task_id",
    "operator",
    "state_at_generation",
    "start_time",
    "end_time",
    "duration_seconds",
    "try_number",
    "max_tries",
}

VALID_STATES = {"SUCCESS", "FAILED", "SKIPPED", "UPSTREAM_FAILED"}


def validate_audit_report(report: dict[str, Any]) -> list[str]:
    """Return all audit-report integrity issues."""
    errors: list[str] = []

    if not isinstance(report, dict):
        return ["Audit report must be a JSON object."]

    missing_fields = REQUIRED_AUDIT_FIELDS - report.keys()
    if missing_fields:
        errors.append(f"Missing audit fields: {sorted(missing_fields)}")
        return errors

    tasks = report["tasks"]
    if not isinstance(tasks, list):
        return ["The tasks field must be a list."]

    expected_count = report["task_count"]
    recorded_count = report["recorded_task_count"]

    if not isinstance(expected_count, int) or expected_count < 0:
        errors.append("task_count must be a non-negative integer.")
    elif len(tasks) != expected_count:
        errors.append(
            f"Task count mismatch: expected {expected_count}, found {len(tasks)}."
        )

    if not isinstance(recorded_count, int) or recorded_count < 0:
        errors.append("recorded_task_count must be a non-negative integer.")
    elif recorded_count != len(tasks):
        errors.append(
            f"Recorded task count mismatch: expected {len(tasks)}, "
            f"found {recorded_count}."
        )

    task_ids: list[str] = []
    task_states: list[str] = []

    for index, task in enumerate(tasks):
        prefix = f"Task at index {index}"

        if not isinstance(task, dict):
            errors.append(f"{prefix} must be a JSON object.")
            continue

        missing = REQUIRED_TASK_FIELDS - task.keys()
        if missing:
            errors.append(f"{prefix} missing fields: {sorted(missing)}")
            continue

        task_id = task["task_id"]
        if not isinstance(task_id, str) or not task_id.strip():
            errors.append(f"{prefix} has an invalid task_id.")
        else:
            task_ids.append(task_id)

        state = task["state_at_generation"]
        if state not in VALID_STATES:
            errors.append(f"{prefix} has invalid state: {state!r}.")
        else:
            task_states.append(state)

        duration = task["duration_seconds"]
        if (
            isinstance(duration, bool)
            or not isinstance(duration, (int, float))
            or duration < 0
        ):
            errors.append(f"{prefix} has an invalid duration_seconds.")

        for field in ("try_number", "max_tries"):
            value = task[field]
            if isinstance(value, bool) or not isinstance(value, int) or value < 0:
                errors.append(f"{prefix} has an invalid {field}.")

        if (
            isinstance(task["try_number"], int)
            and isinstance(task["max_tries"], int)
            and task["try_number"] > task["max_tries"] + 1
        ):
            errors.append(f"{prefix} exceeds its allowed retry count.")

        for field in ("start_time", "end_time"):
            value = task[field]
            if not isinstance(value, str) or not value.strip():
                errors.append(f"{prefix} has an invalid {field}.")

    if len(task_ids) != len(set(task_ids)):
        errors.append("Duplicate task IDs found in audit report.")

    final_status = report["final_execution_status"]
    if final_status not in {"SUCCESS", "FAILED"}:
        errors.append(f"Invalid final execution status: {final_status!r}.")

    generation_status = report["execution_status_at_generation"]
    if generation_status not in {"SUCCESS", "FAILED", "RUNNING"}:
        errors.append(f"Invalid generation status: {generation_status!r}.")

    if final_status == "SUCCESS" and any(
        state != "SUCCESS" for state in task_states
    ):
        errors.append("DAG reports SUCCESS but one or more tasks are not SUCCESS.")

    if final_status == "FAILED" and all(
        state == "SUCCESS" for state in task_states
    ):
        errors.append("DAG reports FAILED but all recorded tasks are SUCCESS.")

    total_duration = report["total_duration_seconds"]
    if (
        isinstance(total_duration, bool)
        or not isinstance(total_duration, (int, float))
        or total_duration < 0
    ):
        errors.append("Invalid total_duration_seconds.")

    return errors


def validate_audit_file(file_path: str | Path) -> list[str]:
    """Load and validate an audit JSON file."""
    path = Path(file_path)

    if not path.is_file():
        return [f"Audit file not found: {path}"]

    try:
        with path.open("r", encoding="utf-8") as file:
            report = json.load(file)
    except (json.JSONDecodeError, OSError) as exc:
        return [f"Unable to read audit report: {exc}"]

    return validate_audit_report(report)


def main() -> int:
    import argparse

    parser = argparse.ArgumentParser(
        description="Validate CogniStream Airflow execution audit reports."
    )
    parser.add_argument("audit_file", help="Path to an audit JSON file.")
    args = parser.parse_args()

    errors = validate_audit_file(args.audit_file)

    if errors:
        print("AUDIT VALIDATION FAILED")
        for error in errors:
            print(f"- {error}")
        return 1

    print("AUDIT VALIDATION PASSED")
    print(f"Validated file: {args.audit_file}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
