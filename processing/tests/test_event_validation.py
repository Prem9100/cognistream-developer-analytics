import unittest
from datetime import datetime, timezone

import polars as pl

from processing.validate_events import validate_event_dataframe


class TestEventDataValidation(unittest.TestCase):

    def setUp(self):
        self.events = [
            {
                "event_id": "event-001",
                "developer_id": "DEV001",
                "session_id": "SESSION001",
                "event_type": "coding",
                "event_timestamp": "2026-12-31T09:00:00+00:00",
                "source": "IDE",
                "duration_seconds": 1800,
                "metadata": "Coding session",
            },
            {
                "event_id": "event-002",
                "developer_id": "DEV001",
                "session_id": "SESSION001",
                "event_type": "interruption",
                "event_timestamp": "2026-12-31T09:10:00+00:00",
                "source": "SLACK",
                "duration_seconds": 120,
                "metadata": "Slack interruption",
            },
        ]

    def test_valid_events_are_accepted(self):
        result = validate_event_dataframe(pl.DataFrame(self.events))
        self.assertEqual(result.height, 2)
        self.assertEqual(result.width, 8)

    def test_events_are_sorted_chronologically(self):
        result = validate_event_dataframe(pl.DataFrame(self.events[::-1]))
        timestamps = result["event_timestamp"].to_list()
        self.assertEqual(timestamps, sorted(timestamps))

    def test_duplicate_event_ids_are_rejected(self):
        events = self.events + [self.events[0]]
        with self.assertRaisesRegex(ValueError, "Duplicate event IDs"):
            validate_event_dataframe(pl.DataFrame(events))

    def test_negative_duration_is_rejected(self):
        events = [dict(event) for event in self.events]
        events[0]["duration_seconds"] = -10
        with self.assertRaisesRegex(ValueError, "Negative event durations"):
            validate_event_dataframe(pl.DataFrame(events))

    def test_invalid_duration_is_rejected(self):
        events = [dict(event) for event in self.events]
        events[0]["duration_seconds"] = "invalid"
        with self.assertRaisesRegex(ValueError, "valid integers"):
            validate_event_dataframe(pl.DataFrame(events))

    def test_invalid_timestamp_is_rejected(self):
        events = [dict(event) for event in self.events]
        events[0]["event_timestamp"] = "not-a-timestamp"
        with self.assertRaisesRegex(ValueError, "Invalid event timestamps"):
            validate_event_dataframe(pl.DataFrame(events))

    def test_missing_column_is_rejected(self):
        df = pl.DataFrame({
            "event_id": ["event-001"],
            "developer_id": ["DEV001"],
        })
        with self.assertRaisesRegex(ValueError, "Missing columns"):
            validate_event_dataframe(df)

    def test_null_values_are_rejected(self):
        events = [dict(event) for event in self.events]
        events[0]["metadata"] = None
        with self.assertRaisesRegex(ValueError, "Null values"):
            validate_event_dataframe(pl.DataFrame(events))

    def test_blank_text_values_are_rejected(self):
        events = [dict(event) for event in self.events]
        events[0]["developer_id"] = "   "
        with self.assertRaisesRegex(ValueError, "Empty values"):
            validate_event_dataframe(pl.DataFrame(events))

    def test_empty_dataframe_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "no events"):
            validate_event_dataframe(pl.DataFrame())

    def test_whitespace_is_normalized(self):
        events = [dict(event) for event in self.events]
        events[0]["developer_id"] = "  DEV001  "
        result = validate_event_dataframe(pl.DataFrame(events))
        self.assertEqual(result["developer_id"][0], "DEV001")

    def test_multiple_blank_fields_are_rejected(self):
        events = [dict(event) for event in self.events]
        events[0]["developer_id"] = " "
        events[0]["session_id"] = " "
        with self.assertRaisesRegex(ValueError, "Empty values"):
            validate_event_dataframe(pl.DataFrame(events))

    def test_large_dataset_is_validated(self):
        events = []
        for index in range(1000):
            event = dict(self.events[0])
            event["event_id"] = f"event-{index:04d}"
            event["event_timestamp"] = (
                f"2026-12-{(index % 28) + 1:02d}T09:00:00+00:00"
            )
            events.append(event)

        result = validate_event_dataframe(pl.DataFrame(events))
        self.assertEqual(result.height, 1000)
        self.assertEqual(result["event_id"].n_unique(), 1000)


if __name__ == "__main__":
    unittest.main()
