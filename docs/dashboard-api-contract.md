# CogniStream Dashboard API Contract

## Endpoint

GET /api/dashboard/overview

## Purpose

Provide aggregated developer analytics to the React dashboard.

## Expected response sections

### 1. metrics
- total_sessions
- coding_hours
- average_focus_minutes
- context_switches

### 2. weekly_focus
- day
- focus_hours
- interruption_hours

### 3. source_distribution
- source
- events

### 4. recent_activities
- developer_id
- event_type
- source
- event_timestamp
- duration_seconds

## Frontend configuration

The API base URL is configured through:

VITE_API_BASE_URL=http://localhost:8000

## Frontend service

Location: frontend/src/services/dashboardService.js

Function: getDashboardOverview()

## Current implementation status

The API service is prepared, but the FastAPI endpoint is planned for Week 4.

The existing React dashboard continues to display its sample data until backend integration is completed.
