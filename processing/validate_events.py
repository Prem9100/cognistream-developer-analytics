import json
from pathlib import Path

import polars as pl

INPUT_FILE = Path("data/raw/mock_developer_events.json")

REQUIRED_COLUMNS = [
    "event_id",
    "developer_id",
    "session_id",
    "event_type",
    "event_timestamp",
    "source",
    "duration_seconds",
    "metadata",
]


def main():
    with INPUT_FILE.open("r", encoding="utf-8") as file:
        events = json.load(file)

    df = pl.DataFrame(events)

    missing_columns = [
        column for column in REQUIRED_COLUMNS
        if column not in df.columns
    ]

    if missing_columns:
        raise ValueError(f"Missing columns: {missing_columns}")

    print("Total records:", df.height)
    print("Total columns:", df.width)
    print("Missing values:", df.null_count().sum_horizontal()[0])
    print("Duplicate event IDs:", df["event_id"].n_unique() != df.height)

    print("\nEvents by source:")
    print(
        df.group_by("source")
        .agg(pl.len().alias("total_events"))
        .sort("source")
    )

    print("\nEvents by type:")
    print(
        df.group_by("event_type")
        .agg(pl.len().alias("total_events"))
        .sort("event_type")
    )

    assert df.height == 30, "Unexpected number of events"
    assert not missing_columns, "Required columns are missing"
    assert df["event_id"].n_unique() == df.height, "Duplicate event IDs found"
    assert df.null_count().sum_horizontal()[0] == 0, "Null values found"
    assert df["duration_seconds"].min() >= 0, "Invalid event duration"

    print("\nValidation successful!")


if __name__ == "__main__":
    main()
