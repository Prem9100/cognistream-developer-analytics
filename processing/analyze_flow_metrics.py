from datetime import timedelta
from pathlib import Path

import polars as pl


INPUT_FILE = Path("data/processed/airflow_cleaned_developer_events.json")
OUTPUT_DIR = Path("data/processed")

SESSION_REPORT = OUTPUT_DIR / "developer_flow_session_summary.csv"
DEVELOPER_REPORT = OUTPUT_DIR / "developer_flow_productivity_summary.csv"
DAILY_TREND_REPORT = OUTPUT_DIR / "developer_daily_productivity_trends.csv"
WEEKLY_TREND_REPORT = OUTPUT_DIR / "developer_weekly_productivity_trends.csv"
FOCUS_CLASSIFICATION_REPORT = OUTPUT_DIR / "developer_focus_classification.csv"
COGNITIVE_LOAD_REPORT = OUTPUT_DIR / "developer_cognitive_load_analysis.csv"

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
        pl.col("developer_id").cast(pl.String).str.strip_chars(),
        pl.col("session_id").cast(pl.String).str.strip_chars(),
        pl.col("event_type").cast(pl.String).str.to_lowercase().str.strip_chars(),
        pl.col("duration_seconds").cast(pl.Int64, strict=True),
    )

    if df.schema["event_timestamp"] == pl.String:
        df = df.with_columns(
            pl.col("event_timestamp").str.to_datetime(
                time_zone="UTC",
                strict=True,
            )
        )

    if df.null_count().sum_horizontal()[0] > 0:
        raise ValueError("Null values found in flow analytics input.")

    if df.filter(pl.col("duration_seconds") < 0).height:
        raise ValueError("Negative event durations found.")

    if df.filter(
        ~pl.col("event_type").is_in(["coding", "commit", "interruption"])
    ).height:
        raise ValueError("Unsupported event type found.")

    return df.sort("event_timestamp")


def calculate_interrupted_coding_seconds(df: pl.DataFrame) -> pl.DataFrame:
    intervals = {}

    for event in df.to_dicts():
        if event["event_type"] not in ("coding", "interruption"):
            continue

        key = (event["developer_id"], event["session_id"])
        start = event["event_timestamp"]
        end = start + timedelta(seconds=event["duration_seconds"])

        intervals.setdefault(key, {"coding": [], "interruption": []})
        intervals[key][event["event_type"]].append((start, end))

    results = []

    for (developer_id, session_id), groups in intervals.items():
        overlaps = []

        for coding_start, coding_end in groups["coding"]:
            for interruption_start, interruption_end in groups["interruption"]:
                overlap_start = max(coding_start, interruption_start)
                overlap_end = min(coding_end, interruption_end)

                if overlap_end > overlap_start:
                    overlaps.append((overlap_start, overlap_end))

        overlaps.sort()
        merged = []

        for start, end in overlaps:
            if merged and start <= merged[-1][1]:
                merged[-1] = (
                    merged[-1][0],
                    max(merged[-1][1], end),
                )
            else:
                merged.append((start, end))

        interrupted_seconds = sum(
            (end - start).total_seconds()
            for start, end in merged
        )

        results.append({
            "developer_id": developer_id,
            "session_id": session_id,
            "interrupted_coding_seconds": int(interrupted_seconds),
        })

    if not results:
        return pl.DataFrame(
            schema={
                "developer_id": pl.String,
                "session_id": pl.String,
                "interrupted_coding_seconds": pl.Int64,
            }
        )

    return pl.DataFrame(results)


def build_flow_metrics(df: pl.DataFrame):
    df = prepare_events(df)

    if df.is_empty():
        raise ValueError("No events available for flow analytics.")

    session_summary = (
        df.group_by(["developer_id", "session_id"])
        .agg(
            (pl.col("event_type") == "coding").sum().alias("coding_events"),
            (pl.col("event_type") == "interruption").sum().alias(
                "interruption_count"
            ),
            (pl.col("event_type") == "commit").sum().alias("commit_count"),
            pl.when(pl.col("event_type") == "coding")
            .then(pl.col("duration_seconds"))
            .otherwise(0)
            .sum()
            .alias("coding_duration_seconds"),
            pl.when(pl.col("event_type") == "interruption")
            .then(pl.col("duration_seconds"))
            .otherwise(0)
            .sum()
            .alias("interruption_duration_seconds"),
        )
    )

    overlap_df = calculate_interrupted_coding_seconds(df)

    session_summary = session_summary.join(
        overlap_df,
        on=["developer_id", "session_id"],
        how="left",
    ).with_columns(
        pl.col("interrupted_coding_seconds").fill_null(0)
    )

    session_summary = session_summary.with_columns(
        (
            pl.col("coding_duration_seconds")
            - pl.col("interrupted_coding_seconds")
        ).clip(lower_bound=0).alias("uninterrupted_coding_seconds")
    )

    session_summary = session_summary.with_columns(
        pl.when(pl.col("coding_duration_seconds") > 0)
        .then(
            (
                pl.col("uninterrupted_coding_seconds")
                / pl.col("coding_duration_seconds")
                * 100
            ).round(2)
        )
        .otherwise(0.0)
        .alias("focus_ratio_percent")
    )

    session_summary = session_summary.with_columns(
        pl.when(pl.col("coding_duration_seconds") > 0)
        .then(
            (
                pl.col("interruption_count")
                / (pl.col("coding_duration_seconds") / 3600)
            ).round(2)
        )
        .otherwise(0.0)
        .alias("context_switches_per_coding_hour")
    ).sort(["developer_id", "session_id"])

    developer_summary = (
        session_summary.group_by("developer_id")
        .agg(
            pl.len().alias("total_sessions"),
            pl.col("coding_events").sum(),
            pl.col("interruption_count").sum(),
            pl.col("commit_count").sum(),
            pl.col("coding_duration_seconds").sum(),
            pl.col("interruption_duration_seconds").sum(),
            pl.col("interrupted_coding_seconds").sum(),
            pl.col("uninterrupted_coding_seconds").sum(),
        )
        .with_columns(
            pl.when(pl.col("coding_duration_seconds") > 0)
            .then(
                (
                    pl.col("uninterrupted_coding_seconds")
                    / pl.col("coding_duration_seconds")
                    * 100
                ).round(2)
            )
            .otherwise(0.0)
            .alias("focus_ratio_percent")
        )
        .with_columns(
            pl.when(pl.col("coding_duration_seconds") > 0)
            .then(
                (
                    pl.col("interruption_count")
                    / (pl.col("coding_duration_seconds") / 3600)
                ).round(2)
            )
            .otherwise(0.0)
            .alias("context_switches_per_coding_hour")
        )
        .sort("developer_id")
    )

    return session_summary, developer_summary



def classify_developer_focus(df: pl.DataFrame) -> pl.DataFrame:
    """Classify developer focus using the calculated focus ratio."""

    if df.is_empty():
        raise ValueError("Cannot classify focus for an empty dataset.")

    if "developer_id" not in df.columns:
        raise ValueError("Missing required column: developer_id")

    if "focus_ratio_percent" not in df.columns:
        raise ValueError("Missing required column: focus_ratio_percent")

    return (
        df.with_columns(
            pl.when(pl.col("focus_ratio_percent") >= 80)
            .then(pl.lit("High Focus"))
            .when(pl.col("focus_ratio_percent") >= 50)
            .then(pl.lit("Moderate Focus"))
            .otherwise(pl.lit("Low Focus"))
            .alias("focus_classification")
        )
        .sort("developer_id")
    )

def calculate_daily_interrupted_seconds(df: pl.DataFrame) -> pl.DataFrame:
    intervals = {}

    for event in df.to_dicts():
        if event["event_type"] not in ("coding", "interruption"):
            continue

        key = (
            event["developer_id"],
            event["event_timestamp"].date()
        )
        start = event["event_timestamp"]
        end = start + timedelta(seconds=event["duration_seconds"])

        intervals.setdefault(key, {"coding": [], "interruption": []})
        intervals[key][event["event_type"]].append((start, end))

    results = []

    for (developer_id, event_date), groups in intervals.items():
        overlaps = []

        for coding_start, coding_end in groups["coding"]:
            for interruption_start, interruption_end in groups["interruption"]:
                overlap_start = max(coding_start, interruption_start)
                overlap_end = min(coding_end, interruption_end)

                if overlap_end > overlap_start:
                    overlaps.append((overlap_start, overlap_end))

        overlaps.sort()
        merged = []

        for start, end in overlaps:
            if merged and start <= merged[-1][1]:
                merged[-1] = (
                    merged[-1][0],
                    max(merged[-1][1], end)
                )
            else:
                merged.append((start, end))

        interrupted_seconds = sum(
            (end - start).total_seconds()
            for start, end in merged
        )

        results.append({
            "developer_id": developer_id,
            "event_date": event_date,
            "interrupted_coding_seconds": int(interrupted_seconds)
        })

    if not results:
        return pl.DataFrame(
            schema={
                "developer_id": pl.String,
                "event_date": pl.Date,
                "interrupted_coding_seconds": pl.Int64
            }
        )

    return pl.DataFrame(results)


def build_developer_daily_trends(df: pl.DataFrame) -> pl.DataFrame:
    df = prepare_events(df)

    if df.is_empty():
        raise ValueError("No events available for daily trend analytics.")

    df = df.with_columns(
        pl.col("event_timestamp").dt.date().alias("event_date")
    )

    daily = (
        df.group_by(["developer_id", "event_date"])
        .agg(
            (pl.col("event_type") == "coding").sum().alias("coding_events"),
            (pl.col("event_type") == "interruption").sum().alias("interruption_count"),
            (pl.col("event_type") == "commit").sum().alias("commit_count"),
            pl.when(pl.col("event_type") == "coding")
            .then(pl.col("duration_seconds"))
            .otherwise(0)
            .sum()
            .alias("coding_duration_seconds"),
            pl.when(pl.col("event_type") == "interruption")
            .then(pl.col("duration_seconds"))
            .otherwise(0)
            .sum()
            .alias("interruption_duration_seconds")
        )
    )

    overlap = calculate_daily_interrupted_seconds(df)

    daily = daily.join(
        overlap,
        on=["developer_id", "event_date"],
        how="left"
    ).with_columns(
        pl.col("interrupted_coding_seconds").fill_null(0)
    )

    daily = daily.with_columns(
        (
            pl.col("coding_duration_seconds")
            - pl.col("interrupted_coding_seconds")
        ).clip(lower_bound=0).alias("uninterrupted_coding_seconds")
    )

    daily = daily.with_columns(
        (pl.col("coding_duration_seconds") / 3600).round(2).alias("coding_hours"),
        (pl.col("uninterrupted_coding_seconds") / 3600).round(2).alias(
            "uninterrupted_coding_hours"
        ),
        pl.when(pl.col("coding_duration_seconds") > 0)
        .then(
            (
                pl.col("uninterrupted_coding_seconds")
                / pl.col("coding_duration_seconds")
                * 100
            ).round(2)
        )
        .otherwise(0.0)
        .alias("focus_ratio_percent"),
        pl.when(pl.col("coding_duration_seconds") > 0)
        .then(
            (
                pl.col("interruption_count")
                / (pl.col("coding_duration_seconds") / 3600)
            ).round(2)
        )
        .otherwise(0.0)
        .alias("context_switches_per_coding_hour")
    )

    return daily.sort(["event_date", "developer_id"])



def build_developer_weekly_trends(df: pl.DataFrame) -> pl.DataFrame:
    """Build weekly productivity trends and compare consecutive calendar weeks."""

    daily = build_developer_daily_trends(df)

    weekly = (
        daily.with_columns(
            pl.col("event_date")
            .cast(pl.Datetime)
            .dt.truncate("1w")
            .cast(pl.Date)
            .alias("week_start")
        )
        .group_by(["developer_id", "week_start"])
        .agg(
            pl.col("coding_events").sum(),
            pl.col("interruption_count").sum(),
            pl.col("commit_count").sum(),
            pl.col("coding_duration_seconds").sum(),
            pl.col("interruption_duration_seconds").sum(),
            pl.col("interrupted_coding_seconds").sum(),
            pl.col("uninterrupted_coding_seconds").sum()
        )
        .sort(["developer_id", "week_start"])
        .with_columns(
            (pl.col("coding_duration_seconds") / 3600)
            .round(2)
            .alias("coding_hours"),
            (pl.col("uninterrupted_coding_seconds") / 3600)
            .round(2)
            .alias("uninterrupted_coding_hours"),
            pl.when(pl.col("coding_duration_seconds") > 0)
            .then(
                (
                    pl.col("uninterrupted_coding_seconds")
                    / pl.col("coding_duration_seconds")
                    * 100
                ).round(2)
            )
            .otherwise(0.0)
            .alias("focus_ratio_percent"),
            pl.when(pl.col("coding_duration_seconds") > 0)
            .then(
                (
                    pl.col("interruption_count")
                    / (pl.col("coding_duration_seconds") / 3600)
                ).round(2)
            )
            .otherwise(0.0)
            .alias("context_switches_per_coding_hour")
        )
    )

    previous_week = weekly.select(
        "developer_id",
        pl.col("week_start").dt.offset_by("7d").alias("week_start"),
        pl.col("coding_hours").alias("previous_week_coding_hours"),
        pl.col("commit_count").alias("previous_week_commit_count"),
        pl.col("focus_ratio_percent").alias("previous_week_focus_ratio_percent")
    )

    weekly = weekly.join(
        previous_week,
        on=["developer_id", "week_start"],
        how="left"
    ).with_columns(
        pl.when(pl.col("previous_week_coding_hours") > 0)
        .then(
            (
                (
                    pl.col("coding_hours")
                    - pl.col("previous_week_coding_hours")
                )
                / pl.col("previous_week_coding_hours")
                * 100
            ).round(2)
        )
        .otherwise(None)
        .alias("coding_hours_change_percent"),
        pl.when(pl.col("previous_week_commit_count") > 0)
        .then(
            (
                (
                    pl.col("commit_count").cast(pl.Float64)
                    - pl.col("previous_week_commit_count").cast(pl.Float64)
                )
                / pl.col("previous_week_commit_count").cast(pl.Float64)
                * 100
            ).round(2)
        )
        .otherwise(None)
        .alias("commit_count_change_percent"),
        (
            pl.col("focus_ratio_percent")
            - pl.col("previous_week_focus_ratio_percent")
        ).round(2).alias("focus_ratio_change_percentage_points")
    )

    return weekly.sort(["week_start", "developer_id"])

def main():
    if not INPUT_FILE.exists():
        raise FileNotFoundError(f"Input dataset not found: {INPUT_FILE}")

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    df = pl.read_json(INPUT_FILE)
    sessions, developers = build_flow_metrics(df)
    daily_trends = build_developer_daily_trends(df)
    weekly_trends = build_developer_weekly_trends(df)

    developers = classify_developer_focus(developers)

    cognitive_report = analyze_developer_cognitive_load(developers)

    focus_report = developers.select([
        "developer_id",
        "focus_ratio_percent",
        "focus_classification"
    ])

    sessions.write_csv(SESSION_REPORT)
    developers.write_csv(DEVELOPER_REPORT)
    daily_trends.write_csv(DAILY_TREND_REPORT)
    weekly_trends.write_csv(WEEKLY_TREND_REPORT)
    focus_report.write_csv(FOCUS_CLASSIFICATION_REPORT)
    cognitive_report.write_csv(COGNITIVE_LOAD_REPORT)

    print("COGNISTREAM - ADVANCED FLOW ANALYTICS")
    print("=" * 55)
    print("Events analyzed:", df.height)

    print("\nSESSION FLOW METRICS")
    print(sessions)

    print("\nDEVELOPER PRODUCTIVITY METRICS")
    print(developers)

    print("\nDAILY DEVELOPER PRODUCTIVITY TRENDS")
    print(daily_trends)

    print("\nWEEKLY DEVELOPER PRODUCTIVITY TRENDS")
    print(weekly_trends)

    print("\nDEVELOPER FOCUS CLASSIFICATION")
    print(focus_report)

    print("\nGenerated reports:")
    print(SESSION_REPORT)
    print(DEVELOPER_REPORT)
    print(DAILY_TREND_REPORT)
    print(WEEKLY_TREND_REPORT)
    print(FOCUS_CLASSIFICATION_REPORT)
    print(COGNITIVE_LOAD_REPORT)





def analyze_developer_cognitive_load(df: pl.DataFrame) -> pl.DataFrame:
    """Calculate developer cognitive-load indicators from productivity metrics."""

    required = [
        "developer_id",
        "coding_duration_seconds",
        "interruption_count",
        "interruption_duration_seconds",
        "interrupted_coding_seconds",
    ]

    missing = [column for column in required if column not in df.columns]
    if missing:
        raise ValueError(f"Missing required columns: {missing}")

    if df.is_empty():
        raise ValueError("Cannot analyze cognitive load for an empty dataset.")

    result = df.with_columns(
        pl.when(pl.col("coding_duration_seconds") > 0)
        .then(
            pl.col("interruption_count")
            / (pl.col("coding_duration_seconds") / 3600)
        )
        .otherwise(0.0)
        .round(2)
        .alias("interruption_frequency_per_hour"),

        pl.when(pl.col("interruption_count") > 0)
        .then(
            pl.col("interruption_duration_seconds")
            / pl.col("interruption_count")
        )
        .otherwise(0.0)
        .round(2)
        .alias("average_interruption_duration_seconds"),

        pl.when(pl.col("coding_duration_seconds") > 0)
        .then(
            pl.col("interrupted_coding_seconds")
            / pl.col("coding_duration_seconds") * 100
        )
        .otherwise(0.0)
        .round(2)
        .alias("coding_time_lost_percent"),
    )

    return result.with_columns(
        pl.when(
            (pl.col("interruption_frequency_per_hour") >= 4)
            | (pl.col("coding_time_lost_percent") >= 20)
        )
        .then(pl.lit("High Cognitive Load"))
        .when(
            (pl.col("interruption_frequency_per_hour") >= 2)
            | (pl.col("coding_time_lost_percent") >= 10)
        )
        .then(pl.lit("Moderate Cognitive Load"))
        .otherwise(pl.lit("Low Cognitive Load"))
        .alias("cognitive_load_classification")
    ).sort("developer_id")


if __name__ == "__main__":
    main()
