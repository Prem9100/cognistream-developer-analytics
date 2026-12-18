from pathlib import Path

import polars as pl

INPUT_FILE = Path("data/processed/cleaned_developer_events.json")
OUTPUT_DIR = Path("data/processed")

DEVELOPER_REPORT = OUTPUT_DIR / "developer_productivity_summary.csv"
HOURLY_REPORT = OUTPUT_DIR / "hourly_interruption_trends.csv"
SOURCE_REPORT = OUTPUT_DIR / "source_performance_summary.csv"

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


def prepare_events(df: pl.DataFrame) -> pl.DataFrame:
    missing = [column for column in REQUIRED_COLUMNS if column not in df.columns]
    if missing:
        raise ValueError(f"Missing required columns: {missing}")

    df = df.with_columns(
        pl.col("event_type").cast(pl.String).str.to_lowercase().str.strip_chars(),
        pl.col("source").cast(pl.String).str.to_uppercase().str.strip_chars(),
        pl.col("duration_seconds").cast(pl.Int64, strict=True),
    )

    if df.schema["event_timestamp"] == pl.String:
        df = df.with_columns(
            pl.col("event_timestamp").str.to_datetime(
                time_zone="UTC",
                strict=True
            )
        )

    return df


def build_analytics(df: pl.DataFrame):
    df = prepare_events(df)

    if df.is_empty():
        raise ValueError("No events available for analytics.")

    if df.filter(pl.col("duration_seconds") < 0).height:
        raise ValueError("Negative event durations found.")

    developer_summary = (
        df.group_by("developer_id")
        .agg(
            pl.len().alias("total_events"),
            pl.col("session_id").n_unique().alias("total_sessions"),
            pl.col("duration_seconds").sum().alias("total_duration_seconds"),
            pl.when(pl.col("event_type") == "coding")
            .then(pl.col("duration_seconds"))
            .otherwise(0)
            .sum()
            .alias("coding_duration_seconds"),
            (pl.col("event_type") == "coding")
            .sum()
            .alias("coding_events"),
            (pl.col("event_type") == "interruption")
            .sum()
            .alias("interruption_count"),
            (pl.col("event_type") == "context_switch")
            .sum()
            .alias("context_switch_count"),
        )
        .with_columns(
            pl.when(pl.col("total_events") > 0)
            .then(
                (
                    pl.col("interruption_count")
                    / pl.col("total_events")
                    * 100
                ).round(2)
            )
            .otherwise(0.0)
            .alias("interruption_rate_percent")
        )
        .sort("developer_id")
    )

    hourly_interruptions = (
        df.filter(pl.col("event_type") == "interruption")
        .with_columns(
            pl.col("event_timestamp").dt.hour().alias("hour_of_day")
        )
        .group_by("hour_of_day")
        .agg(
            pl.len().alias("interruption_count"),
            pl.col("duration_seconds").sum().alias(
                "interruption_duration_seconds"
            ),
        )
        .sort("hour_of_day")
    )

    source_summary = (
        df.group_by("source")
        .agg(
            pl.len().alias("total_events"),
            pl.col("duration_seconds").sum().alias(
                "total_duration_seconds"
            ),
            (pl.col("event_type") == "interruption")
            .sum()
            .alias("interruption_count"),
            (pl.col("event_type") == "coding")
            .sum()
            .alias("coding_event_count"),
        )
        .sort("source")
    )

    return developer_summary, hourly_interruptions, source_summary


def main():
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    if not INPUT_FILE.exists():
        raise FileNotFoundError(
            f"Cleaned event file not found: {INPUT_FILE}. "
            "Run processing/process_events.py first."
        )

    df = pl.read_json(INPUT_FILE)

    developer, hourly, source = build_analytics(df)

    developer.write_csv(DEVELOPER_REPORT)
    hourly.write_csv(HOURLY_REPORT)
    source.write_csv(SOURCE_REPORT)

    print("CogniStream advanced analytics completed!")
    print("------------------------------------------")
    print("Total events analyzed:", df.height)
    print("Unique developers:", df["developer_id"].n_unique())

    print("\nDeveloper productivity:")
    print(developer)

    print("\nHourly interruption trends:")
    print(hourly)

    print("\nSource performance:")
    print(source)

    print("\nGenerated reports:")
    print(DEVELOPER_REPORT)
    print(HOURLY_REPORT)
    print(SOURCE_REPORT)


if __name__ == "__main__":
    main()
