import json
import uuid
import random
from pathlib import Path
from datetime import datetime, timedelta, timezone

from faker import Faker

fake = Faker()
random.seed(42)
Faker.seed(42)

OUTPUT_DIR = Path("data/raw")
OUTPUT_FILE = OUTPUT_DIR / "mock_developer_events.json"

DEVELOPERS = ["DEV001", "DEV002", "DEV003", "DEV004", "DEV005"]

EVENT_CONFIG = {
    "GITHUB": [
        ("commit", "Developer committed code", 60, 300),
        ("pull_request", "Developer created a pull request", 120, 600),
    ],
    "SLACK": [
        ("interruption", "Slack notification interrupted focus", 30, 180),
        ("message", "Developer received a Slack message", 20, 120),
    ],
    "IDE": [
        ("coding", "Developer completed a coding session", 600, 3600),
        ("context_switch", "Developer switched between coding tasks", 30, 300),
    ],
}


def generate_event():
    source = random.choice(list(EVENT_CONFIG.keys()))
    event_type, description, min_duration, max_duration = random.choice(
        EVENT_CONFIG[source]
    )

    event_time = fake.date_time_between(
        start_date="-7d",
        end_date="now",
        tzinfo=timezone.utc
    )

    return {
        "event_id": str(uuid.uuid4()),
        "developer_id": random.choice(DEVELOPERS),
        "session_id": f"SESSION{random.randint(1, 20):03d}",
        "event_type": event_type,
        "event_timestamp": event_time.isoformat(),
        "source": source,
        "duration_seconds": random.randint(min_duration, max_duration),
        "metadata": description
    }


def main():
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    events = [generate_event() for _ in range(30)]

    events.sort(key=lambda event: event["event_timestamp"])

    with OUTPUT_FILE.open("w", encoding="utf-8") as file:
        json.dump(events, file, indent=4)

    print("Mock event generation completed!")
    print(f"Total events: {len(events)}")
    print(f"Output file: {OUTPUT_FILE}")


if __name__ == "__main__":
    main()
