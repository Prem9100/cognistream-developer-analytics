# Day 12 – Member 4: React Dashboard API Integration

**Team Member:** Killi Jaya Madhuri
**Module:** React + Tremor Dashboard
**Branch:** `member-4-react-dashboard`
**Date:** 29 December 2026

## Objectives

- Connect the React dashboard to the FastAPI backend.
- Replace static preview values in the main analytics sections with API data.
- Connect weekly analytics to the backend response.
- Validate the frontend using ESLint and a production build.

## Work Completed

### 1. FastAPI backend

Created `backend/main.py` with endpoints:

- `GET /` – API information.
- `GET /health` – health check.
- `GET /api/dashboard/overview` – dashboard analytics data.

The overview endpoint reads processed CSV files from `data/processed` and returns metrics and datasets for developer productivity, daily trends, weekly trends, cognitive load, focus classification and sessions.

CORS was configured for the local React development server.

### 2. React API integration

Updated `frontend/src/App.jsx` to retrieve dashboard data through `getDashboardOverview()`.

Added:
- API loading state.
- API error handling.
- Dynamic KPI metrics.
- API-backed developer productivity information.
- API-backed focus classification.
- API-backed cognitive-load analysis.
- API-backed daily focus trends.
- API-backed weekly analytics.

Updated `frontend/src/components/WeeklyAnalytics.jsx` to receive weekly trend records through the `weeklyTrends` prop.

### 3. Backend dependencies

Created `backend/requirements.txt` containing:

- FastAPI 0.170.3
- Uvicorn 0.58.0
- Pandas 3.1.2

## Validation Results

- FastAPI server started successfully on `127.0.0.1:8000`.
- API documentation endpoint `/docs` returned HTTP 200.
- Dashboard overview API returned valid JSON.
- API data included 15 developer events, 9,000 coding seconds, 95.38% average focus ratio and 8,584 uninterrupted seconds.
- Weekly analytics displayed DEV001 data for the weeks starting 14 December and 21 December 2026.
- Frontend ESLint: Passed.
- Vite production build: Passed.

## Data Scope and Limitations

The locally available processed CSV files contained data for DEV001 only. Therefore, the live dashboard validation covered one developer rather than the full five-developer dataset.

The production build reported a JavaScript bundle-size warning because a generated chunk exceeded 500 kB. The build still completed successfully.

## Deliverables

- `backend/main.py`
- `backend/requirements.txt`
- `frontend/src/App.jsx`
- `frontend/src/components/WeeklyAnalytics.jsx`
- `docs/daily/Day-12-Member-4.md`

## Conclusion

Day 12 work connected the React dashboard to the FastAPI backend and replaced static preview data in the main analytics sections with API-backed values. API testing, ESLint validation and the production build completed successfully.
