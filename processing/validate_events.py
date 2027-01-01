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

TEXT_COLUMNS = [
    "event_id",
    "developer_id",
    "session_id",
    "event_type",
    "event_timestamp",
    "source",
    "metadata",
]


def validate_event_dataframe(df: pl.DataFrame) -> pl.DataFrame:
    """Validate and standardize developer event records."""

    if df.is_empty():
        raise ValueError("Input dataset contains no events.")

    missing_columns = [
        column for column in REQUIRED_COLUMNS
        if column not in df.columns
    ]

    if missing_columns:
        raise ValueError(f"Missing columns: {missing_columns}")

    df = df.select(REQUIRED_COLUMNS)

    # Standardize text values in one Polars operation.
    df = df.with_columns([
        pl.col(column).cast(pl.String).str.strip_chars()
        for column in TEXT_COLUMNS
    ])

    # Check null values across all required columns.
    null_counts = df.null_count().row(0)
    if any(count > 0 for count in null_counts):
        raise ValueError("Null values found in required event data.")

    # Check blank text values using one combined expression.
    blank_condition = pl.any_horizontal([
        pl.col(column) == "" for column in TEXT_COLUMNS
    ])

    if df.filter(blank_condition).height > 0:
        raise ValueError("Empty values found in required text columns.")

    # Validate duration values.
    try:
        df = df.with_columns(
            pl.col("duration_seconds").cast(pl.Int64, strict=True)
        )
    except Exception as exc:
        raise ValueError(
            "Duration values must be valid integers."
        ) from exc

    if df.filter(pl.col("duration_seconds") < 0).height > 0:
        raise ValueError("Negative event durations found.")

    # Validate timestamps.
    try:
        df = df.with_columns(
            pl.col("event_timestamp").str.to_datetime(
                time_zone="UTC",
                strict=True,
            )
        )
    except Exception as exc:
        raise ValueError("Invalid event timestamps found.") from exc

    # Reject duplicate event IDs.
    if df["event_id"].n_unique() != df.height:
        raise ValueError("Duplicate event IDs found.")

    return df.sort("event_timestamp")


def main():
    if not INPUT_FILE.exists():
        raise FileNotFoundError(f"Input dataset not found: {INPUT_FILE}")

    with INPUT_FILE.open("r", encoding="utf-8") as file:
        events = json.load(file)

    if not isinstance(events, list):
        raise ValueError("Input JSON must contain a list of events.")

    if not events:
        raise ValueError("Input JSON contains no events.")

    df = validate_event_dataframe(pl.DataFrame(events))

    print("Total records:", df.height)
    print("Total columns:", df.width)
    print("Missing values:", df.null_count().sum_horizontal()[0])
    print("Duplicate event IDs:", False)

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

    print("\nValidation successful!")


if __name__ == "__main__":
    main()
