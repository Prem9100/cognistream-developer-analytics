import json
import subprocess
import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent

STAGES = [
    ("Generate mock events", "processing/generate_events.py"),
    ("Validate raw events", "processing/validate_events.py"),
    ("Clean and transform events", "processing/process_events.py"),
    ("Generate advanced analytics", "processing/analyze_events.py"),
]

EXPECTED_OUTPUTS = [
    "data/raw/mock_developer_events.json",
    "data/processed/cleaned_developer_events.json",
    "data/processed/developer_activity_summary.csv",
    "data/processed/developer_productivity_summary.csv",
    "data/processed/hourly_interruption_trends.csv",
    "data/processed/source_performance_summary.csv",
]


def run_stage(name, script):
    print(f"\n{'=' * 65}")
    print(f"STAGE: {name}")
    print(f"{'=' * 65}")

    subprocess.run(
        [sys.executable, script],
        cwd=ROOT_DIR,
        check=True,
    )


def verify_outputs():
    print(f"\n{'=' * 65}")
    print("FINAL OUTPUT VERIFICATION")
    print(f"{'=' * 65}")

    missing = []

    for relative_path in EXPECTED_OUTPUTS:
        path = ROOT_DIR / relative_path

        if path.exists() and path.stat().st_size > 0:
            print(f"[OK] {relative_path}")
        else:
            print(f"[MISSING] {relative_path}")
            missing.append(relative_path)

    if missing:
        raise FileNotFoundError(
            "Pipeline output verification failed: "
            + ", ".join(missing)
        )

    raw_file = ROOT_DIR / EXPECTED_OUTPUTS[0]

    with raw_file.open("r", encoding="utf-8") as file:
        events = json.load(file)

    if len(events) != 30:
        raise ValueError(
            f"Expected 30 generated events, found {len(events)}."
        )

    print(f"\nVerified event count: {len(events)}")
    print("All expected output files are present.")


def run_tests():
    print(f"\n{'=' * 65}")
    print("STAGE: AUTOMATED TESTS")
    print(f"{'=' * 65}")

    subprocess.run(
        [
            sys.executable,
            "-m",
            "unittest",
            "discover",
            "-s",
            "processing/tests",
            "-v",
        ],
        cwd=ROOT_DIR,
        check=True,
    )


def main():
    print("COGNISTREAM END-TO-END DATA PIPELINE")
    print("Starting pipeline execution...")

    for name, script in STAGES:
        run_stage(name, script)

    verify_outputs()
    run_tests()

    print(f"\n{'=' * 65}")
    print("PIPELINE COMPLETED SUCCESSFULLY")
    print("All processing stages, output checks and tests passed.")
    print(f"{'=' * 65}")


if __name__ == "__main__":
    main()
