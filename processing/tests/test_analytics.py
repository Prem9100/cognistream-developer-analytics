import unittest
from datetime import datetime, timezone

import polars as pl

from processing.analyze_events import build_analytics


class TestDeveloperAnalytics(unittest.TestCase):

    def setUp(self):
        self.events = pl.DataFrame({
            "event_id": ["e1", "e2", "e3", "e4"],
            "developer_id": ["DEV001", "DEV001", "DEV001", "DEV002"],
            "session_id": ["S1", "S1", "S1", "S2"],
            "event_type": [
                "coding",
                "interruption",
                "context_switch",
                "coding",
            ],
            "event_timestamp": [
                datetime(2026, 12, 18, 9, 0, tzinfo=timezone.utc),
                datetime(2026, 12, 18, 10, 0, tzinfo=timezone.utc),
                datetime(2026, 12, 18, 10, 5, tzinfo=timezone.utc),
                datetime(2026, 12, 18, 11, 0, tzinfo=timezone.utc),
            ],
            "source": ["IDE", "SLACK", "GITHUB", "IDE"],
            "duration_seconds": [1800, 120, 60, 2400],
            "metadata": ["Coding", "Notification", "PR review", "Coding"],
        })

    def test_developer_count(self):
        developer, _, _ = build_analytics(self.events)
        self.assertEqual(developer.height, 2)

    def test_coding_duration(self):
        developer, _, _ = build_analytics(self.events)
        dev1 = developer.filter(
            pl.col("developer_id") == "DEV001"
        ).row(0, named=True)
        self.assertEqual(dev1["coding_duration_seconds"], 1800)

    def test_interruption_count(self):
        developer, _, _ = build_analytics(self.events)
        dev1 = developer.filter(
            pl.col("developer_id") == "DEV001"
        ).row(0, named=True)
        self.assertEqual(dev1["interruption_count"], 1)

    def test_context_switch_count(self):
        developer, _, _ = build_analytics(self.events)
        dev1 = developer.filter(
            pl.col("developer_id") == "DEV001"
        ).row(0, named=True)
        self.assertEqual(dev1["context_switch_count"], 1)

    def test_hourly_interruption(self):
        _, hourly, _ = build_analytics(self.events)
        self.assertEqual(hourly.height, 1)
        self.assertEqual(hourly["interruption_count"][0], 1)
        self.assertEqual(hourly["hour_of_day"][0], 10)

    def test_source_summary(self):
        _, _, source = build_analytics(self.events)
        self.assertEqual(source.height, 3)


if __name__ == "__main__":
    unittest.main()
