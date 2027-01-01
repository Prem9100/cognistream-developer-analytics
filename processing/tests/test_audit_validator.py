import copy
import unittest

from processing.audit_validator import validate_audit_report


def sample_report():
    return {
        "project": "CogniStream",
        "dag_id": "cognistream_event_extraction",
        "run_id": "manual__test",
        "execution_status_at_generation": "SUCCESS",
        "final_execution_status": "SUCCESS",
        "task_count": 2,
        "recorded_task_count": 2,
        "total_duration_seconds": 10.5,
        "tasks": [
            {
                "task_id": "extract_github_events",
                "operator": "PythonOperator",
                "state_at_generation": "SUCCESS",
                "start_time": "2027-01-01T10:00:00+00:00",
                "end_time": "2027-01-01T10:00:05+00:00",
                "duration_seconds": 5.0,
                "try_number": 1,
                "max_tries": 2,
            },
            {
                "task_id": "process_events_with_polars",
                "operator": "PythonOperator",
                "state_at_generation": "SUCCESS",
                "start_time": "2027-01-01T10:00:05+00:00",
                "end_time": "2027-01-01T10:00:10+00:00",
                "duration_seconds": 5.0,
                "try_number": 1,
                "max_tries": 2,
            },
        ],
    }


class TestAuditValidator(unittest.TestCase):

    def test_valid_audit_report(self):
        self.assertEqual(validate_audit_report(sample_report()), [])

    def test_missing_required_field(self):
        report = sample_report()
        del report["dag_id"]
        self.assertTrue(validate_audit_report(report))

    def test_duplicate_task_ids(self):
        report = sample_report()
        report["tasks"][1]["task_id"] = report["tasks"][0]["task_id"]
        self.assertTrue(
            any("Duplicate task IDs" in error
                for error in validate_audit_report(report))
        )

    def test_task_count_mismatch(self):
        report = sample_report()
        report["task_count"] = 3
        self.assertTrue(
            any("Task count mismatch" in error
                for error in validate_audit_report(report))
        )

    def test_recorded_count_mismatch(self):
        report = sample_report()
        report["recorded_task_count"] = 1
        self.assertTrue(
            any("Recorded task count mismatch" in error
                for error in validate_audit_report(report))
        )

    def test_invalid_task_state(self):
        report = sample_report()
        report["tasks"][0]["state_at_generation"] = "UNKNOWN"
        self.assertTrue(
            any("invalid state" in error
                for error in validate_audit_report(report))
        )

    def test_negative_task_duration(self):
        report = sample_report()
        report["tasks"][0]["duration_seconds"] = -5
        self.assertTrue(
            any("invalid duration_seconds" in error
                for error in validate_audit_report(report))
        )

    def test_success_with_failed_task(self):
        report = sample_report()
        report["tasks"][0]["state_at_generation"] = "FAILED"
        self.assertTrue(
            any("DAG reports SUCCESS" in error
                for error in validate_audit_report(report))
        )

    def test_failed_dag_with_all_successful_tasks(self):
        report = sample_report()
        report["final_execution_status"] = "FAILED"
        self.assertTrue(
            any("DAG reports FAILED" in error
                for error in validate_audit_report(report))
        )

    def test_negative_total_duration(self):
        report = sample_report()
        report["total_duration_seconds"] = -1
        self.assertTrue(
            any("total_duration_seconds" in error
                for error in validate_audit_report(report))
        )

    def test_non_object_report(self):
        self.assertTrue(validate_audit_report([]))

    def test_invalid_task_object(self):
        report = sample_report()
        report["tasks"][0] = "invalid"
        self.assertTrue(validate_audit_report(report))


if __name__ == "__main__":
    unittest.main()
