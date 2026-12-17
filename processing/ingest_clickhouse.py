import json
import re
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

CONTAINER = "cognistream-clickhouse"
TABLE = "cognistream.developer_events"

INPUT_FILE = Path(
    sys.argv[1] if len(sys.argv) > 1
    else "data/processed/cleaned_developer_events.json"
)

REQUIRED_FIELDS = [
    "event_id",
    "developer_id",
    "session_id",
    "event_type",
    "event_timestamp",
    "source",
    "duration_seconds",
    "metadata",
]

VALID_SOURCES = {"GITHUB", "SLACK", "IDE"}

UUID_PATTERN = re.compile(
    r"^[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-"
    r"[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-"
    r"[0-9a-fA-F]{12}$"
)


def execute_query(query, input_data=None):
    command = [
        "docker", "exec", "-i",
        CONTAINER,
        "clickhouse-client",
        "--query", query
    ]

    result = subprocess.run(
        command,
        input=input_data,
        capture_output=True,
        text=True,
        encoding="utf-8"
    )

    if result.returncode != 0:
        raise RuntimeError(
            "ClickHouse command failed:\n" + result.stderr
        )

    return result.stdout.strip()


def load_and_validate_events():
    if not INPUT_FILE.exists():
        raise FileNotFoundError(
            f"Input file not found: {INPUT_FILE}"
        )

    with INPUT_FILE.open("r", encoding="utf-8") as file:
        events = json.load(file)

    if not isinstance(events, list) or not events:
        raise ValueError("Input must contain a non-empty event list.")

    validated = []

    for index, event in enumerate(events, start=1):
        if not isinstance(event, dict):
            raise ValueError(f"Event {index} is not an object.")

        missing = [
            field for field in REQUIRED_FIELDS
            if field not in event
        ]

        if missing:
            raise ValueError(
                f"Event {index} is missing fields: {missing}"
            )

        for field in REQUIRED_FIELDS:
            if event[field] is None:
                raise ValueError(
                    f"Null value in {field}, event {index}."
                )

        event_id = str(event["event_id"]).strip()

        if not UUID_PATTERN.fullmatch(event_id):
            raise ValueError(f"Invalid UUID in event {index}.")

        source = str(event["source"]).strip().upper()

        if source not in VALID_SOURCES:
            raise ValueError(f"Invalid source in event {index}.")

        duration = int(event["duration_seconds"])

        if duration < 0:
            raise ValueError(f"Negative duration in event {index}.")

        timestamp = datetime.fromisoformat(
            str(event["event_timestamp"]).replace("Z", "+00:00")
        )

        if timestamp.tzinfo is None:
            raise ValueError(
                f"Timezone missing in event {index}."
            )

        timestamp = timestamp.astimezone(timezone.utc)

        validated.append({
            "event_id": event_id,
            "developer_id": str(event["developer_id"]).strip(),
            "session_id": str(event["session_id"]).strip(),
            "event_type": str(event["event_type"]).strip(),
            "event_timestamp": timestamp.strftime(
                "%Y-%m-%d %H:%M:%S.%f"
            )[:-3],
            "source": source,
            "duration_seconds": duration,
            "metadata": str(event["metadata"]).strip(),
        })

    ids = [event["event_id"] for event in validated]

    if len(ids) != len(set(ids)):
        raise ValueError("Duplicate event IDs found in input.")

    return validated


def find_existing_ids(events):
    existing_ids = set()
    batch_size = 500

    for start in range(0, len(events), batch_size):
        batch = events[start:start + batch_size]

        ids = ", ".join(
            f"toUUID('{event['event_id']}')"
            for event in batch
        )

        query = (
            f"SELECT toString(event_id) FROM {TABLE} "
            f"WHERE event_id IN ({ids}) "
            "FORMAT TabSeparated"
        )

        result = execute_query(query)

        if result:
            existing_ids.update(result.splitlines())

    return existing_ids


def insert_events(events):
    payload = "\n".join(
        json.dumps(event, ensure_ascii=False)
        for event in events
    ) + "\n"

    query = (
        f"INSERT INTO {TABLE} "
        "(event_id, developer_id, session_id, event_type, "
        "event_timestamp, source, duration_seconds, metadata) "
        "FORMAT JSONEachRow"
    )

    execute_query(query, input_data=payload)


def main():
    events = load_and_validate_events()

    print("Input validation successful.")
    print("Events loaded:", len(events))

    existing_ids = find_existing_ids(events)

    new_events = [
        event for event in events
        if event["event_id"] not in existing_ids
    ]

    print("Already existing events:", len(existing_ids))
    print("New events to insert:", len(new_events))

    if new_events:
        insert_events(new_events)
        print("Insertion completed.")
    else:
        print("No new events to insert.")

    total = execute_query(
        f"SELECT count() FROM {TABLE}"
    )

    print("Total records currently in ClickHouse:", total)
    print("\nIngestion process completed successfully.")


if __name__ == "__main__":
    main()
