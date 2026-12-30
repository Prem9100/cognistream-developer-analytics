import json
from pathlib import Path

import polars as pl


INPUT_FILE = Path("data/raw/all_developer_events.json")
OUTPUT_DIR = Path("data/processed")

CLEANED_FILE = OUTPUT_DIR / "airflow_cleaned_developer_events.json"
SUMMARY_FILE = OUTPUT_DIR / "airflow_developer_activity_summary.csv"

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

VALID_EVENTS = {
    "GITHUB": {"commit"},
    "SLACK": {"interruption"},
    "IDE": {"coding"},
}


def main():
    print("COGNISTREAM - AIRFLOW EVENT PROCESSING")
    print("=" * 50)

    if not INPUT_FILE.exists():
        raise FileNotFoundError(
            f"Airflow input dataset not found: {INPUT_FILE}"
        )

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    with INPUT_FILE.open("r", encoding="utf-8") as file:
        events = json.load(file)

    if not isinstance(events, list) or not events:
        raise ValueError("Input dataset is empty or invalid.")

    df = pl.DataFrame(events)

    missing_columns = [
        column for column in REQUIRED_COLUMNS
        if column not in df.columns
    ]

    if missing_columns:
        raise ValueError(f"Missing required columns: {missing_columns}")

    df = df.select(REQUIRED_COLUMNS)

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

    df = df.with_columns(
        pl.col("duration_seconds").cast(pl.Int64, strict=True)
    )

    if df.null_count().sum_horizontal()[0] > 0:
        raise ValueError("Null values found in the dataset.")

    for column in text_columns:
        if df.filter(pl.col(column) == "").height > 0:
            raise ValueError(f"Empty values found in {column}.")

    if df.filter(pl.col("duration_seconds") < 0).height > 0:
        raise ValueError("Negative event durations found.")

    invalid_sources = df.filter(
        ~pl.col("source").is_in(list(VALID_EVENTS.keys()))
    )

    if invalid_sources.height > 0:
        raise ValueError("Invalid event source found.")

    for source, allowed_types in VALID_EVENTS.items():
        invalid_types = df.filter(
            (pl.col("source") == source)
            & (~pl.col("event_type").is_in(list(allowed_types)))
        )

        if invalid_types.height > 0:
            raise ValueError(
                f"Invalid event type found for source {source}."
            )

    original_count = df.height

    df = df.with_columns(
        pl.col("event_timestamp").str.to_datetime(
            time_zone="UTC",
            strict=True,
        )
    )

    df = df.unique(
        subset=["event_id"],
        keep="first",
        maintain_order=True,
    )

    duplicates_removed = original_count - df.height

    df = df.sort("event_timestamp")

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

    output_df = df.with_columns(
        pl.col("event_timestamp").dt.to_string(
            "%Y-%m-%dT%H:%M:%S%.3f%:z"
        )
    )

    temp_file = CLEANED_FILE.with_suffix(".json.tmp")
    output_df.write_json(temp_file)
    temp_file.replace(CLEANED_FILE)

    temp_summary = SUMMARY_FILE.with_suffix(".csv.tmp")
    summary.write_csv(temp_summary)
    temp_summary.replace(SUMMARY_FILE)

    print("\nPROCESSING RESULTS")
    print("-" * 50)
    print("Original events:", original_count)
    print("Duplicates removed:", duplicates_removed)
    print("Cleaned events:", df.height)
    print("Unique developers:", df["developer_id"].n_unique())
    print("Total duration:", df["duration_seconds"].sum(), "seconds")

    print("\nEVENTS BY SOURCE")
    print(
        df.group_by("source")
        .agg(pl.len().alias("total_events"))
        .sort("source")
    )

    print("\nACTIVITY SUMMARY")
    print(summary)

    print("\nGENERATED FILES")
    print(CLEANED_FILE)
    print(SUMMARY_FILE)

    print("\nAirflow event processing completed successfully!")


if __name__ == "__main__":
    main()
