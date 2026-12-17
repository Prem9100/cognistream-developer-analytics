import json
from pathlib import Path

import polars as pl

INPUT_FILE = Path("data/raw/mock_developer_events.json")
OUTPUT_DIR = Path("data/processed")
CLEANED_FILE = OUTPUT_DIR / "cleaned_developer_events.json"
SUMMARY_FILE = OUTPUT_DIR / "developer_activity_summary.csv"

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

VALID_SOURCES = ["GITHUB", "SLACK", "IDE"]


def main():
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    with INPUT_FILE.open("r", encoding="utf-8") as file:
        events = json.load(file)

    if not events:
        raise ValueError("Input JSON contains no events.")

    df = pl.DataFrame(events)

    missing_columns = [
        column for column in REQUIRED_COLUMNS
        if column not in df.columns
    ]

    if missing_columns:
        raise ValueError(f"Missing columns: {missing_columns}")

    df = df.select(REQUIRED_COLUMNS)

    # Standardize text fields.
    text_columns = [
        "event_id",
        "developer_id",
        "session_id",
        "event_type",
        "event_timestamp",
        "source",
        "metadata",
    ]

    df = df.with_columns([
        pl.col(column).cast(pl.String).str.strip_chars()
        for column in text_columns
    ])

    # Convert duration into an integer.
    df = df.with_columns(
        pl.col("duration_seconds").cast(pl.Int64, strict=True)
    )

    # Validate required values.
    if df.null_count().sum_horizontal()[0] > 0:
        raise ValueError("Null values found in required event data.")

    for column in text_columns:
        if df.filter(pl.col(column) == "").height > 0:
            raise ValueError(f"Empty values found in {column}.")

    if df.filter(pl.col("duration_seconds") < 0).height > 0:
        raise ValueError("Negative event durations found.")

    invalid_sources = df.filter(
        ~pl.col("source").is_in(VALID_SOURCES)
    )

    if invalid_sources.height > 0:
        raise ValueError("Invalid event sources found.")

    # Parse timestamps into UTC datetime values.
    df = df.with_columns(
        pl.col("event_timestamp").str.to_datetime(
            time_zone="UTC",
            strict=True
        )
    )

    # Remove duplicate event IDs, keeping the first occurrence.
    original_count = df.height
    df = df.unique(
        subset=["event_id"],
        keep="first",
        maintain_order=True
    )
    duplicates_removed = original_count - df.height

    # Sort events chronologically.
    df = df.sort("event_timestamp")

    # Calculate activity summary.
    summary = (
        df.group_by(["developer_id", "source", "event_type"])
        .agg(
            pl.len().alias("total_events"),
            pl.col("duration_seconds").sum().alias(
                "total_duration_seconds"
            ),
            pl.col("duration_seconds").mean().round(2).alias(
                "average_duration_seconds"
            ),
        )
        .sort(["developer_id", "source", "event_type"])
    )

    # Preserve the common eight-field schema in the output JSON.
    output_df = df.with_columns(
        pl.col("event_timestamp").dt.to_string(
            "%Y-%m-%dT%H:%M:%S%.3f%:z"
        )
    )

    output_df.write_json(CLEANED_FILE)
    summary.write_csv(SUMMARY_FILE)

    print("CogniStream data processing completed!")
    print("----------------------------------------")
    print("Original events:", original_count)
    print("Duplicates removed:", duplicates_removed)
    print("Cleaned events:", df.height)
    print("Output columns:", len(output_df.columns))
    print("Unique developers:", df["developer_id"].n_unique())
    print("Total duration (seconds):", df["duration_seconds"].sum())
    print("\nEvents by source:")
    print(
        df.group_by("source")
        .agg(pl.len().alias("total_events"))
        .sort("source")
    )
    print("\nActivity summary:")
    print(summary)
    print("\nGenerated files:")
    print(CLEANED_FILE)
    print(SUMMARY_FILE)


if __name__ == "__main__":
    main()
