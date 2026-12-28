import unittest
from datetime import datetime, timezone

import polars as pl

from processing.analyze_flow_metrics import build_flow_metrics, build_developer_daily_trends, build_developer_weekly_trends, classify_developer_focus, analyze_developer_cognitive_load


class TestFlowMetrics(unittest.TestCase):

    def setUp(self):
        self.events = [
            {
                "event_id": "event-001",
                "developer_id": "DEV001",
                "session_id": "SESSION001",
                "event_type": "coding",
                "event_timestamp": "2026-12-22T10:00:00+00:00",
                "source": "IDE",
                "duration_seconds": 1800,
                "metadata": "Coding session",
            },
            {
                "event_id": "event-002",
                "developer_id": "DEV001",
                "session_id": "SESSION001",
                "event_type": "interruption",
                "event_timestamp": "2026-12-22T10:10:00+00:00",
                "source": "SLACK",
                "duration_seconds": 120,
                "metadata": "Slack interruption",
            },
            {
                "event_id": "event-003",
                "developer_id": "DEV001",
                "session_id": "SESSION001",
                "event_type": "commit",
                "event_timestamp": "2026-12-22T10:35:00+00:00",
                "source": "GITHUB",
                "duration_seconds": 300,
                "metadata": "GitHub commit",
            },
        ]

    def test_calculates_coding_and_interruption_metrics(self):
        sessions, developers = build_flow_metrics(pl.DataFrame(self.events))

        self.assertEqual(sessions.height, 1)
        self.assertEqual(sessions["coding_duration_seconds"][0], 1800)
        self.assertEqual(sessions["interruption_count"][0], 1)
        self.assertEqual(sessions["interrupted_coding_seconds"][0], 120)
        self.assertEqual(sessions["uninterrupted_coding_seconds"][0], 1680)

        self.assertAlmostEqual(
            sessions["focus_ratio_percent"][0],
            93.33,
            places=2,
        )

        self.assertEqual(developers["total_sessions"][0], 1)
        self.assertEqual(developers["commit_count"][0], 1)

    def test_interruption_outside_coding_does_not_reduce_focus(self):
        events = [dict(event) for event in self.events]
        events[1]["event_timestamp"] = "2026-12-22T12:00:00+00:00"

        sessions, _ = build_flow_metrics(pl.DataFrame(events))

        self.assertEqual(sessions["interrupted_coding_seconds"][0], 0)
        self.assertEqual(sessions["uninterrupted_coding_seconds"][0], 1800)
        self.assertEqual(sessions["focus_ratio_percent"][0], 100.0)

    def test_overlapping_interruptions_are_not_double_counted(self):
        events = [dict(event) for event in self.events]

        events.append({
            "event_id": "event-004",
            "developer_id": "DEV001",
            "session_id": "SESSION001",
            "event_type": "interruption",
            "event_timestamp": "2026-12-22T10:11:00+00:00",
            "source": "SLACK",
            "duration_seconds": 120,
            "metadata": "Second Slack interruption",
        })

        sessions, _ = build_flow_metrics(pl.DataFrame(events))

        self.assertEqual(sessions["interrupted_coding_seconds"][0], 180)
        self.assertEqual(sessions["interruption_count"][0], 2)

    def test_multiple_sessions_are_separated(self):
        events = [dict(event) for event in self.events]

        second_session = dict(events[0])
        second_session["event_id"] = "event-005"
        second_session["session_id"] = "SESSION002"
        second_session["event_timestamp"] = "2026-12-22T14:00:00+00:00"

        events.append(second_session)

        sessions, developers = build_flow_metrics(pl.DataFrame(events))

        self.assertEqual(sessions.height, 2)
        self.assertEqual(developers["total_sessions"][0], 2)

    def test_negative_duration_is_rejected(self):
        events = [dict(event) for event in self.events]
        events[0]["duration_seconds"] = -10

        with self.assertRaises(ValueError):
            build_flow_metrics(pl.DataFrame(events))

    def test_missing_column_is_rejected(self):
        df = pl.DataFrame({
            "developer_id": ["DEV001"],
            "event_type": ["coding"],
        })

        with self.assertRaises(ValueError):
            build_flow_metrics(df)

    def test_empty_dataset_is_rejected(self):
        with self.assertRaises(ValueError):
            build_flow_metrics(pl.DataFrame(self.events[:0]))


    def test_daily_trends_group_events_by_developer_and_date(self):
        trends = build_developer_daily_trends(pl.DataFrame(self.events))

        self.assertEqual(trends.height, 1)
        self.assertEqual(trends["developer_id"][0], "DEV001")
        self.assertEqual(str(trends["event_date"][0]), "2026-12-22")
        self.assertEqual(trends["coding_events"][0], 1)
        self.assertEqual(trends["interruption_count"][0], 1)
        self.assertEqual(trends["commit_count"][0], 1)
        self.assertEqual(trends["coding_duration_seconds"][0], 1800)
        self.assertEqual(trends["interrupted_coding_seconds"][0], 120)
        self.assertAlmostEqual(trends["focus_ratio_percent"][0], 93.33, places=2)

    def test_daily_trends_separate_developers(self):
        events = [dict(event) for event in self.events]
        second_developer = dict(events[0])
        second_developer["event_id"] = "event-006"
        second_developer["developer_id"] = "DEV002"
        events.append(second_developer)

        trends = build_developer_daily_trends(pl.DataFrame(events))

        self.assertEqual(trends.height, 2)
        self.assertEqual(set(trends["developer_id"].to_list()), {"DEV001", "DEV002"})

    def test_daily_trends_separate_dates(self):
        events = [dict(event) for event in self.events]
        next_day = dict(events[0])
        next_day["event_id"] = "event-007"
        next_day["event_timestamp"] = "2026-12-23T10:00:00+00:00"
        events.append(next_day)

        trends = build_developer_daily_trends(pl.DataFrame(events))

        self.assertEqual(trends.height, 2)
        self.assertEqual(
            {str(value) for value in trends["event_date"].to_list()},
            {"2026-12-22", "2026-12-23"}
        )

    def test_daily_trends_reject_empty_dataset(self):
        with self.assertRaises(ValueError):
            build_developer_daily_trends(pl.DataFrame(self.events[:0]))



class TestDeveloperFocusClassification(unittest.TestCase):

    def setUp(self):
        self.data = pl.DataFrame({
            "developer_id": ["DEV001", "DEV002", "DEV003", "DEV004", "DEV005"],
            "focus_ratio_percent": [95.0, 80.0, 79.99, 50.0, 49.99]
        })

    def test_high_focus_classification(self):
        result = classify_developer_focus(self.data)
        self.assertEqual(result.filter(
            pl.col("developer_id") == "DEV001"
        )["focus_classification"][0], "High Focus")

    def test_high_focus_boundary(self):
        result = classify_developer_focus(self.data)
        self.assertEqual(result.filter(
            pl.col("developer_id") == "DEV002"
        )["focus_classification"][0], "High Focus")

    def test_moderate_focus_classification(self):
        result = classify_developer_focus(self.data)
        self.assertEqual(result.filter(
            pl.col("developer_id") == "DEV003"
        )["focus_classification"][0], "Moderate Focus")

    def test_moderate_focus_boundary(self):
        result = classify_developer_focus(self.data)
        self.assertEqual(result.filter(
            pl.col("developer_id") == "DEV004"
        )["focus_classification"][0], "Moderate Focus")

    def test_low_focus_classification(self):
        result = classify_developer_focus(self.data)
        self.assertEqual(result.filter(
            pl.col("developer_id") == "DEV005"
        )["focus_classification"][0], "Low Focus")

    def test_empty_dataset_rejected(self):
        with self.assertRaises(ValueError):
            classify_developer_focus(pl.DataFrame())

    def test_missing_required_column_rejected(self):
        invalid_data = pl.DataFrame({"developer_id": ["DEV001"]})
        with self.assertRaises(ValueError):
            classify_developer_focus(invalid_data)


class TestDeveloperCognitiveLoad(unittest.TestCase):

    def setUp(self):
        self.data = pl.DataFrame({
            "developer_id": ["DEV001", "DEV002", "DEV003"],
            "coding_duration_seconds": [3600, 3600, 3600],
            "interruption_count": [2, 4, 1],
            "interruption_duration_seconds": [240, 600, 60],
            "interrupted_coding_seconds": [180, 900, 100],
        })

    def test_cognitive_load_metrics(self):
        result = analyze_developer_cognitive_load(self.data)
        dev = result.filter(pl.col("developer_id") == "DEV001")

        self.assertEqual(dev["interruption_frequency_per_hour"][0], 2.0)
        self.assertEqual(dev["average_interruption_duration_seconds"][0], 120.0)
        self.assertEqual(dev["coding_time_lost_percent"][0], 5.0)
        self.assertEqual(
            dev["cognitive_load_classification"][0],
            "Moderate Cognitive Load"
        )

    def test_high_cognitive_load_classification(self):
        result = analyze_developer_cognitive_load(self.data)
        dev = result.filter(pl.col("developer_id") == "DEV002")

        self.assertEqual(
            dev["cognitive_load_classification"][0],
            "High Cognitive Load"
        )

    def test_low_cognitive_load_classification(self):
        result = analyze_developer_cognitive_load(self.data)
        dev = result.filter(pl.col("developer_id") == "DEV003")

        self.assertEqual(
            dev["cognitive_load_classification"][0],
            "Low Cognitive Load"
        )

    def test_high_load_boundary(self):
        data = self.data.head(1).with_columns(
            pl.lit(4).alias("interruption_count"),
            pl.lit(600).alias("interruption_duration_seconds"),
            pl.lit(300).alias("interrupted_coding_seconds"),
        )
        result = analyze_developer_cognitive_load(data)

        self.assertEqual(
            result["interruption_frequency_per_hour"][0],
            4.0
        )
        self.assertEqual(
            result["cognitive_load_classification"][0],
            "High Cognitive Load"
        )
    def test_empty_dataset_rejected(self):
        with self.assertRaises(ValueError):
            analyze_developer_cognitive_load(pl.DataFrame())

    def test_missing_column_rejected(self):
        invalid = pl.DataFrame({
            "developer_id": ["DEV001"],
            "coding_duration_seconds": [3600]
        })
        with self.assertRaises(ValueError):
            analyze_developer_cognitive_load(invalid)


class TestDeveloperWeeklyTrends(unittest.TestCase):

    def setUp(self):
        self.events = []

        def add_event(event_id, event_type, timestamp, duration):
            self.events.append({
                "event_id": event_id,
                "developer_id": "DEV001",
                "session_id": "SESSION001",
                "event_type": event_type,
                "event_timestamp": timestamp,
                "source": "IDE" if event_type == "coding" else "GITHUB",
                "duration_seconds": duration,
                "metadata": "Weekly trend test"
            })

        # Week 1: 1.5 coding hours and 3 commits.
        add_event("w1-coding", "coding", "2026-12-16T09:00:00+00:00", 5400)

        for i in range(3):
            add_event(
                f"w1-commit-{i}",
                "commit",
                f"2026-12-16T11:{i:02d}:00+00:00",
                60
            )

        # Week 2: 1 coding hour and 2 commits.
        add_event("w2-coding", "coding", "2026-12-22T09:00:00+00:00", 3600)

        for i in range(2):
            add_event(
                f"w2-commit-{i}",
                "commit",
                f"2026-12-22T11:{i:02d}:00+00:00",
                60
            )

        self.data = pl.DataFrame(self.events)

    def test_groups_events_by_calendar_week(self):
        result = build_developer_weekly_trends(self.data)

        self.assertEqual(result.height, 2)
        self.assertEqual(
            result["week_start"].to_list(),
            [
                datetime(2026, 12, 14).date(),
                datetime(2026, 12, 21).date()
            ]
        )

    def test_calculates_weekly_coding_hours_and_commits(self):
        result = build_developer_weekly_trends(self.data)

        first_week = result.row(0, named=True)
        second_week = result.row(1, named=True)

        self.assertEqual(first_week["coding_hours"], 1.5)
        self.assertEqual(first_week["commit_count"], 3)

        self.assertEqual(second_week["coding_hours"], 1.0)
        self.assertEqual(second_week["commit_count"], 2)

    def test_calculates_week_over_week_percentage_changes(self):
        result = build_developer_weekly_trends(self.data)
        second_week = result.row(1, named=True)

        self.assertEqual(
            second_week["coding_hours_change_percent"],
            -33.33
        )
        self.assertEqual(
            second_week["commit_count_change_percent"],
            -33.33
        )

    def test_first_week_has_no_previous_week_comparison(self):
        result = build_developer_weekly_trends(self.data)
        first_week = result.row(0, named=True)

        self.assertIsNone(first_week["previous_week_coding_hours"])
        self.assertIsNone(first_week["coding_hours_change_percent"])
        self.assertIsNone(first_week["commit_count_change_percent"])

    def test_empty_dataset_is_rejected(self):
        with self.assertRaises(ValueError):
            build_developer_weekly_trends(pl.DataFrame())

if __name__ == "__main__":
    unittest.main()
