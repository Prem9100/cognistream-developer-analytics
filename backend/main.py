from pathlib import Path
import pandas as pd

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = PROJECT_ROOT / "data" / "processed"

app = FastAPI(
    title="CogniStream Dashboard API",
    description="Developer productivity and cognitive load analytics",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


def load_csv(filename: str) -> list[dict]:
    file_path = DATA_DIR / filename

    if not file_path.exists():
        raise FileNotFoundError(f"Missing analytics file: {file_path}")

    df = pd.read_csv(file_path)
    df = df.astype(object).where(pd.notna(df), None)
    return df.to_dict(orient="records")


@app.get("/")
def root():
    return {"message": "CogniStream Dashboard API is running"}


@app.get("/health")
def health():
    return {"status": "healthy"}


@app.get("/api/dashboard/overview")
def dashboard_overview():
    try:
        flow = load_csv("developer_flow_productivity_summary.csv")
        weekly = load_csv("developer_weekly_productivity_trends.csv")
        daily = load_csv("developer_daily_productivity_trends.csv")
        cognitive = load_csv("developer_cognitive_load_analysis.csv")
        focus = load_csv("developer_focus_classification.csv")
        sessions = load_csv("developer_flow_session_summary.csv")

        total_events = sum(
            int(row.get("coding_events") or 0)
            + int(row.get("interruption_count") or 0)
            + int(row.get("commit_count") or 0)
            for row in flow
        )

        total_coding_seconds = sum(
            int(row.get("coding_duration_seconds") or 0)
            for row in flow
        )

        total_uninterrupted_seconds = sum(
            int(row.get("uninterrupted_coding_seconds") or 0)
            for row in flow
        )

        total_context_switches = sum(
            float(row.get("context_switches_per_coding_hour") or 0)
            for row in flow
        )

        return {
            "metrics": {
                "total_developer_events": total_events,
                "total_coding_duration_seconds": total_coding_seconds,
                "average_focus_ratio_percent": (
                    round(
                        sum(float(row["focus_ratio_percent"]) for row in flow)
                        / len(flow),
                        2,
                    )
                    if flow else 0
                ),
                "total_uninterrupted_seconds": total_uninterrupted_seconds,
                "context_switches_per_coding_hour": round(
                    total_context_switches, 2
                ),
                "developer_count": len(flow),
            },
            "developers": flow,
            "daily_trends": daily,
            "weekly_trends": weekly,
            "cognitive_load": cognitive,
            "focus_classification": focus,
            "sessions": sessions,
        }

    except FileNotFoundError as error:
        raise HTTPException(status_code=404, detail=str(error))
    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=f"Unable to load dashboard analytics: {error}",
        )
