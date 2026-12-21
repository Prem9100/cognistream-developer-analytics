import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import polars as pl

from processing import process_airflow_events


class TestAirflowEventProcessing(unittest.TestCase):

    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.base_dir = Path(self.temp_dir.name)

        self.input_file = self.base_dir / "input.json"
        self.output_dir = self.base_dir / "processed"

        self.events = [
            {
                "event_id": "event-001",
                "developer_id": "DEV001",
                "session_id": "SESSION001",
                "event_type": "commit",
                "event_timestamp": "2026-12-21T10:00:00+00:00",
                "source": "GITHUB",
                "duration_seconds": 300,
                "metadata": "GitHub commit",
            },
            {
                "event_id": "event-002",
                "developer_id": "DEV001",
                "session_id": "SESSION001",
                "event_type": "coding",
                "event_timestamp": "2026-12-21T10:05:00+00:00",
                "source": "IDE",
                "duration_seconds": 1800,
                "metadata": "IDE coding session",
            },
            {
                "event_id": "event-003",
                "developer_id": "DEV001",
                "session_id": "SESSION001",
                "event_type": "interruption",
                "event_timestamp": "2026-12-21T10:03:00+00:00",
                "source": "SLACK",
                "duration_seconds": 120,
                "metadata": "Slack interruption",
            },
        ]

    def tearDown(self):
        self.temp_dir.cleanup()

    def run_processor(self):
        with patch.object(
            process_airflow_events, "INPUT_FILE", self.input_file
        ), patch.object(
            process_airflow_events, "OUTPUT_DIR", self.output_dir
        ), patch.object(
            process_airflow_events,
            "CLEANED_FILE",
            self.output_dir / "airflow_cleaned_developer_events.json",
        ), patch.object(
            process_airflow_events,
            "SUMMARY_FILE",
            self.output_dir / "airflow_developer_activity_summary.csv",
        ):
            process_airflow_events.main()

    def write_input(self, events):
        self.input_file.write_text(
            json.dumps(events),
            encoding="utf-8",
        )

    def test_cleaned_dataset_contains_valid_events(self):
        self.write_input(self.events)
        self.run_processor()

        output_file = (
            self.output_dir / "airflow_cleaned_developer_events.json"
        )

        cleaned = json.loads(output_file.read_text(encoding="utf-8"))

        self.assertEqual(len(cleaned), 3)
        self.assertEqual(len({e["event_id"] for e in cleaned}), 3)
        self.assertEqual(len(cleaned[0]), 8)

    def test_duplicate_event_ids_are_removed(self):
        duplicate_events = self.events + [self.events[0]]
        self.write_input(duplicate_events)
        self.run_processor()

        output_file = (
            self.output_dir / "airflow_cleaned_developer_events.json"
        )

        cleaned = json.loads(output_file.read_text(encoding="utf-8"))

        self.assertEqual(len(cleaned), 3)
        self.assertEqual(len({e["event_id"] for e in cleaned}), 3)

    def test_events_are_sorted_chronologically(self):
        self.write_input(self.events)
        self.run_processor()

        output_file = (
            self.output_dir / "airflow_cleaned_developer_events.json"
        )

        cleaned = json.loads(output_file.read_text(encoding="utf-8"))
        timestamps = [event["event_timestamp"] for event in cleaned]

        self.assertEqual(timestamps, sorted(timestamps))

    def test_activity_summary_is_generated(self):
        self.write_input(self.events)
        self.run_processor()

        summary_file = (
            self.output_dir / "airflow_developer_activity_summary.csv"
        )

        self.assertTrue(summary_file.exists())

        summary = pl.read_csv(summary_file)

        self.assertEqual(summary.height, 3)
        self.assertIn("total_events", summary.columns)
        self.assertIn("total_duration_seconds", summary.columns)

    def test_invalid_event_source_is_rejected(self):
        invalid_events = [dict(event) for event in self.events]
        invalid_events[0]["source"] = "UNKNOWN"

        self.write_input(invalid_events)

        with self.assertRaises(ValueError):
            self.run_processor()

    def test_negative_duration_is_rejected(self):
        invalid_events = [dict(event) for event in self.events]
        invalid_events[0]["duration_seconds"] = -10

        self.write_input(invalid_events)

        with self.assertRaises(ValueError):
            self.run_processor()


if __name__ == "__main__":
    unittest.main()
