import unittest
from datetime import datetime, timezone

import polars as pl

from processing.analyze_flow_metrics import build_flow_metrics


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


if __name__ == "__main__":
    unittest.main()
