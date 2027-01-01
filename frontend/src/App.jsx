import { useEffect, useState } from "react";
import { getDashboardOverview } from "./services/dashboardService";
import {
  AreaChart,
  BarChart,
  Card,
  Metric,
  Text,
  Title,
} from "@tremor/react";

import "./App.css";
import WeeklyAnalytics from "./components/WeeklyAnalytics";


function formatDuration(seconds) {
  return `${(seconds / 3600).toFixed(2)} hrs`;
}

function App() {
  const [dashboardData, setDashboardData] = useState(null);
  const [apiLoading, setApiLoading] = useState(true);
  const [apiError, setApiError] = useState("");

  useEffect(() => {
    let active = true;

    getDashboardOverview()
      .then((data) => {
        if (active) {
          setDashboardData(data);
          setApiError("");
        }
      })
      .catch((error) => {
        if (active) {
          setApiError(error.message || "Unable to load dashboard data.");
        }
      })
      .finally(() => {
        if (active) setApiLoading(false);
      });

    return () => {
      active = false;
    };
  }, []);

  const flowRows = dashboardData?.developers ?? [];
  const dailyRows = dashboardData?.daily_trends ?? [];
  const cognitiveRows = dashboardData?.cognitive_load ?? [];
  const focusRows = dashboardData?.focus_classification ?? [];

  const metrics = [
    {
      label: "Total Developer Events",
      value: String(dashboardData?.metrics?.total_developer_events ?? 0),
      description: "Events across available developers",
      icon: "EV",
      category: "Data Volume",
      style: "metric-blue",
    },
    {
      label: "Total Coding Duration",
      value: `${((dashboardData?.metrics?.total_coding_duration_seconds ?? 0) / 3600).toFixed(2)} hrs`,
      description: "Recorded coding activity",
      icon: "CD",
      category: "Productivity",
      style: "metric-green",
    },
    {
      label: "Average Focus Ratio",
      value: `${(dashboardData?.metrics?.average_focus_ratio_percent ?? 0).toFixed(2)}%`,
      description: "Uninterrupted coding percentage",
      icon: "FO",
      category: "Focus",
      style: "metric-purple",
    },
    {
      label: "Context Switches / Hour",
      value: String(dashboardData?.metrics?.context_switches_per_coding_hour ?? 0),
      description: "Average switches per coding hour",
      icon: "CS",
      category: "Interruptions",
      style: "metric-orange",
    },
  ];

  const developerFlowData = flowRows.map((item) => ({
    developer: item.developer_id,
    sessions: Number(item.total_sessions ?? 0),
    interruptions: Number(item.interruption_count ?? 0),
    focusRatio: Number(item.focus_ratio_percent ?? 0),
    uninterruptedSeconds: Number(item.uninterrupted_coding_seconds ?? 0),
    contextSwitches: Number(item.context_switches_per_coding_hour ?? 0),
  }));

  const developerFocusClassification = focusRows.map((item) => ({
    developer: item.developer_id,
    focusRatio: Number(item.focus_ratio_percent ?? 0),
    classification: item.focus_classification,
  }));

  const focusClassificationCounts = [
    {
      label: "High Focus",
      count: developerFocusClassification.filter(
        (item) => item.classification === "High Focus"
      ).length,
      style: "focus-high",
    },
    {
      label: "Moderate Focus",
      count: developerFocusClassification.filter(
        (item) => item.classification === "Moderate Focus"
      ).length,
      style: "focus-moderate",
    },
    {
      label: "Low Focus",
      count: developerFocusClassification.filter(
        (item) => item.classification === "Low Focus"
      ).length,
      style: "focus-low",
    },
  ];

  const cognitiveLoadData = cognitiveRows.map((item) => ({
    developer: item.developer_id,
    interruptionFrequency: Number(item.interruption_frequency_per_hour ?? 0),
    averageInterruption: Number(item.average_interruption_duration_seconds ?? 0),
    codingTimeLost: Number(item.coding_time_lost_percent ?? 0),
    classification: item.cognitive_load_classification,
  }));

  const cognitiveLoadCounts = [
    {
      label: "High Cognitive Load",
      count: cognitiveLoadData.filter(
        (item) => item.classification === "High Cognitive Load"
      ).length,
      style: "load-high",
    },
    {
      label: "Moderate Cognitive Load",
      count: cognitiveLoadData.filter(
        (item) => item.classification === "Moderate Cognitive Load"
      ).length,
      style: "load-moderate",
    },
    {
      label: "Low Cognitive Load",
      count: cognitiveLoadData.filter(
        (item) => item.classification === "Low Cognitive Load"
      ).length,
      style: "load-low",
    },
  ];

  const focusComparison = developerFlowData.map((item) => ({
    developer: item.developer,
    "Focus Ratio": item.focusRatio,
  }));

  const dailyFocusTrend = dailyRows.map((item) => ({
    date: item.event_date,
    "Focus Ratio": Number(item.focus_ratio_percent ?? 0),
  }));

  const developerProductivityComparison = developerFlowData.map((item) => ({
    developer: item.developer,
    "Uninterrupted Hours": Number(
      (item.uninterruptedSeconds / 3600).toFixed(2)
    ),
  }));

  const dailyActivityData = dailyRows.map((item) => ({
    date: item.event_date,
    Coding: Number(item.coding_events ?? 0),
    Interruptions: Number(item.interruption_count ?? 0),
    Commits: Number(item.commit_count ?? 0),
  }));

  const dailyDurationData = dailyRows.map((item) => ({
    date: item.event_date,
    "Coding Hours": Number(item.coding_hours ?? 0),
    "Interruption Hours": Number(
      ((item.interruption_duration_seconds ?? 0) / 3600).toFixed(2)
    ),
  }));

  const sessionActivityData = (dashboardData?.sessions ?? []).map((item) => ({
    developer: item.developer_id,
    session: item.session_id,
    codingEvents: Number(item.coding_events ?? 0),
    interruptions: Number(item.interruption_count ?? 0),
    commits: Number(item.commit_count ?? 0),
    focusRatio: Number(item.focus_ratio_percent ?? 0),
    codingHours: Number(((item.coding_duration_seconds ?? 0) / 3600).toFixed(2)),
  }));

  return (
    <main className="dashboard">
      <header className="dashboard-header">
        <div className="brand-section">
          <div className="brand">
            <div className="brand-icon" aria-hidden="true">C</div>
            <span>CogniStream</span>
          </div>
          <p className="header-subtitle">
            Developer Flow-State & Cognitive Load Analytics
          </p>
        </div>

        <div className="header-right">
          <span className="preview-indicator" aria-hidden="true"></span>
          <span>Live Dashboard</span>
        </div>
      </header>

      <section className="welcome-section" aria-labelledby="dashboard-title">
        <div>
          <p className="eyebrow">DEVELOPER ANALYTICS</p>
          <h1 id="dashboard-title">Dashboard Overview</h1>
          <p className="welcome-description">
            Understand developer focus, activity and interruptions.
          </p>
        </div>

        <div className="date-label">
          <span className="sample-dot" aria-hidden="true"></span>
          Live Developer Analytics
        </div>
      </section>

      {apiLoading && (
        <p role="status" className="flow-note">Loading dashboard analytics...</p>
      )}

      {apiError && (
        <p role="alert" className="flow-note">
          Dashboard API error: {apiError}
        </p>
      )}
      <section className="metrics-section" aria-labelledby="metrics-title">
        <div className="section-heading">
          <div>
            <h2 id="metrics-title">Productivity Overview</h2>
            <p>Key indicators from developer activity data</p>
          </div>
          <span className="metrics-count">4 KEY METRICS</span>
        </div>

        <div className="metrics-grid">
          {metrics.map((item) => (
            <Card className="metric-card" key={item.label}>
              <div className="metric-card-top">
                <span className={`metric-icon ${item.style}`} aria-hidden="true">
                  {item.icon}
                </span>
                <span className="metric-category">{item.category}</span>
              </div>

              <Text>{item.label}</Text>
              <Metric>{item.value}</Metric>

              <div className="metric-description">
                <span className="metric-status-dot" aria-hidden="true"></span>
                <Text>{item.description}</Text>
              </div>
            </Card>
          ))}
        </div>
      </section>

      <section className="charts-grid" aria-label="Focus and source analytics">
        <Card className="chart-card">
          <div className="card-heading">
            <Title>Daily Coding vs Interruption Duration</Title>
            <Text>Recorded daily coding and interruption duration</Text>
          </div>

          <AreaChart
            className="chart"
            data={dailyDurationData}
            index="date"
            categories={["Coding Hours", "Interruption Hours"]}
            colors={["emerald", "rose"]}
            valueFormatter={(value) => `${value} hrs`}
            showLegend={true}
            showGridLines={true}
          />
        </Card>

        <Card className="chart-card">
          <div className="card-heading">
            <Title>Daily Developer Events</Title>
            <Text>Coding events, interruptions and commits</Text>
          </div>

          <BarChart
            className="chart"
            data={dailyActivityData}
            categories={["Coding", "Interruptions", "Commits"]}
            index="date"
            colors={["blue", "violet", "amber"]}
            showLabel={true}
            showTooltip={true}
          />
        </Card>
      </section>

      <section className="flow-section" aria-labelledby="flow-title">
        <div className="section-heading">
          <div>
            <h2 id="flow-title">Advanced Flow-State Analytics</h2>
            <p>Developer focus and context-switching insights from ClickHouse</p>
          </div>
          <span className="preview-tag">LIVE API DATA</span>
        </div>

        <div className="flow-grid">
          <Card className="chart-card">
            <div className="card-heading">
              <Title>Developer Focus Ratio</Title>
              <Text>Percentage of coding time estimated as uninterrupted</Text>
            </div>

            <BarChart
              className="chart"
              data={focusComparison}
              index="developer"
              categories={["Focus Ratio"]}
              colors={["emerald"]}
              valueFormatter={(value) => `${value}%`}
              showLegend={false}
              showGridLines={true}
              yAxisWidth={45}
              minValue={0}
              maxValue={100}
            />
          </Card>

          <Card className="chart-card">
            <div className="card-heading">
              <Title>Daily Interruption Trends</Title>
              <Text>Actual interruption counts by recorded date</Text>
            </div>

            <BarChart
              className="chart"
              data={dailyActivityData}
              index="date"
              categories={["Interruptions"]}
              colors={["rose"]}
              showLegend={false}
              showGridLines={true}
              yAxisWidth={35}
            />
          </Card>
        </div>

        <Card className="flow-table-card">
          <div className="card-heading">
            <Title>Developer Flow-State Summary</Title>
            <Text>Session-level analytics aggregated by developer</Text>
          </div>

          <div className="flow-table-wrapper">
            <table className="flow-table">
              <thead>
                <tr>
                  <th>Developer</th>
                  <th>Sessions</th>
                  <th>Interruptions</th>
                  <th>Focus Ratio</th>
                  <th>Uninterrupted Time</th>
                  <th>Switches / Hour</th>
                </tr>
              </thead>
              <tbody>
                {developerFlowData.map((item) => (
                  <tr key={item.developer}>
                    <td><strong>{item.developer}</strong></td>
                    <td>{item.sessions}</td>
                    <td>{item.interruptions}</td>
                    <td>
                      <span className="focus-value">
                        {item.focusRatio.toFixed(2)}%
                      </span>
                    </td>
                    <td>{formatDuration(item.uninterruptedSeconds)}</td>
                    <td>{item.contextSwitches.toFixed(2)}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
          <p className="flow-note">
            Developer flow metrics loaded from the dashboard API. Interruption overlap is an
            estimated metric and may double-count overlapping interruption
            intervals.
          </p>
        </Card>
      </section>

      <section
        className="focus-classification-section"
        aria-labelledby="focus-classification-title"
      >
        <div className="section-heading">
          <div>
            <h2 id="focus-classification-title">
              Developer Focus Classification
            </h2>
            <p>Developer categories based on calculated focus ratio</p>
          </div>
          <span className="preview-tag">LIVE API DATA</span>
        </div>

        <div className="classification-summary-grid">
          {focusClassificationCounts.map((item) => (
            <Card className="classification-card" key={item.label}>
              <Text>{item.label}</Text>
              <Metric className={`classification-count ${item.style}`}>
                {item.count}
              </Metric>
              <Text>
                {item.label === "High Focus"
                  ? "80% and above"
                  : item.label === "Moderate Focus"
                    ? "50% to below 80%"
                    : "Below 50%"}
              </Text>
            </Card>
          ))}
        </div>

        <Card className="classification-table-card">
          <Title>Developer Classification Details</Title>
          <table className="flow-table">
            <thead>
              <tr>
                <th>Developer</th>
                <th>Focus Ratio</th>
                <th>Classification</th>
              </tr>
            </thead>
            <tbody>
              {developerFocusClassification.map((item) => (
                <tr key={item.developer}>
                  <td>{item.developer}</td>
                  <td>{item.focusRatio.toFixed(2)}%</td>
                  <td>
                    <span
                      className={`classification-badge ${item.classification
                        .toLowerCase()
                        .replaceAll(" ", "-")}`}
                    >
                      {item.classification}
                    </span>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
          <p className="flow-note">
            Classification uses project-defined focus ratio thresholds.
            Classification values are loaded from the dashboard API.
          </p>
        </Card>
      </section>
      <section className="cognitive-load-section" aria-labelledby="cognitive-load-title">
        <div className="section-heading">
          <div>
            <h2 id="cognitive-load-title">Developer Cognitive Load Analytics</h2>
            <p>Interruption frequency, interruption duration and coding time lost</p>
          </div>
          <span className="preview-tag">LIVE API DATA</span>
        </div>

        <div className="classification-summary-grid">
          {cognitiveLoadCounts.map((item) => (
            <Card className="classification-card" key={item.label}>
              <Text>{item.label}</Text>
              <Metric className={`classification-count ${item.style}`}>
                {item.count}
              </Metric>
              <Text>
                {item.label === "High Cognitive Load"
                  ? "4+ interruptions/hour or 20%+ time lost"
                  : item.label === "Moderate Cognitive Load"
                    ? "2+ interruptions/hour or 10%+ time lost"
                    : "Below Moderate thresholds"}
              </Text>
            </Card>
          ))}
        </div>

        <Card className="classification-table-card">
          <Title>Cognitive Load by Developer</Title>
          <div className="flow-table-wrapper">
            <table className="flow-table">
              <thead>
                <tr>
                  <th>Developer</th>
                  <th>Interruptions / Hour</th>
                  <th>Avg. Interruption (sec)</th>
                  <th>Coding Time Lost</th>
                  <th>Classification</th>
                </tr>
              </thead>
              <tbody>
                {cognitiveLoadData.map((item) => (
                  <tr key={item.developer}>
                    <td><strong>{item.developer}</strong></td>
                    <td>{item.interruptionFrequency.toFixed(2)}</td>
                    <td>{item.averageInterruption}</td>
                    <td>{item.codingTimeLost.toFixed(2)}%</td>
                    <td>
                      <span className={`classification-badge ${item.style || "load-low"}`}>
                        {item.classification}
                      </span>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
          <p className="flow-note">
            Cognitive load uses project-defined thresholds. Values are a
            Live developer analytics loaded from the dashboard API.
          </p>
        </Card>
      </section>
      <WeeklyAnalytics weeklyTrends={dashboardData?.weekly_trends ?? []} />

      <section className="day8-section" aria-labelledby="day8-title">
        <div className="section-heading">
          <div>
            <h2 id="day8-title">Daily Productivity Insights</h2>
            <p>Focus trends and uninterrupted coding time by developer</p>
          </div>
          <span className="preview-tag">LIVE API DATA</span>
        </div>

        <div className="day8-grid">
          <Card className="chart-card">
            <div className="card-heading">
              <Title>Daily Focus Ratio Trend</Title>
              <Text>DEV001 focus ratio across recorded dates</Text>
            </div>
            <AreaChart
              className="chart"
              data={dailyFocusTrend}
              index="date"
              categories={["Focus Ratio"]}
              colors={["emerald"]}
              valueFormatter={(value) => `${value}%`}
              showLegend={false}
              showGridLines={true}
              minValue={0}
              maxValue={100}
            />
          </Card>

          <Card className="chart-card">
            <div className="card-heading">
              <Title>Developer Productivity Comparison</Title>
              <Text>Uninterrupted coding hours by developer</Text>
            </div>
            <BarChart
              className="chart"
              data={developerProductivityComparison}
              index="developer"
              categories={["Uninterrupted Hours"]}
              colors={["blue"]}
              valueFormatter={(value) => `${value} hrs`}
              showLegend={false}
              showGridLines={true}
            />
          </Card>
        </div>

        <p className="flow-note">
          Daily productivity values are loaded from the dashboard API.
        </p>
      </section>

<section className="lower-grid" aria-label="Activity details">
        <Card className="chart-card">
          <div className="card-heading">
            <Title>Daily Developer Event Activity</Title>
            <Text>Recorded coding, interruption and commit counts</Text>
          </div>

          <BarChart
            className="chart"
            data={dailyActivityData}
            index="date"
            categories={["Coding", "Interruptions", "Commits"]}
            colors={["emerald", "rose", "blue"]}
            showLegend={true}
            showGridLines={true}
          />
        </Card>

        <Card className="activity-card">
          <div className="card-heading">
            <Title>Recent Developer Activity</Title>
            <Text>Recorded developer session summaries</Text>
          </div>

          <div className="activity-list">
            {sessionActivityData.length === 0 ? (
              <p className="flow-note">No session records are currently available.</p>
            ) : (
              sessionActivityData.map((item) => (
                <div className="activity-item" key={`${item.developer}-${item.session}`}>
                  <div className="activity-details">
                    <strong>{item.developer}</strong>
                    <span>Session: {item.session}</span>
                    <small>{item.codingEvents} coding events · {item.commits} commits</small>
                  </div>
                  <div className="activity-meta">
                    <span className="status status-focused">{item.focusRatio.toFixed(2)}% Focus</span>
                    <small>{item.interruptions} interruptions</small>
                  </div>
                </div>
              ))
            )}
          </div>
        </Card>
      </section>

      <footer className="dashboard-footer">
        <span>CogniStream Ã¯Â¿Â½ Developer Productivity Analytics</span>
        <span>Connected to FastAPI - Live API data</span>
      </footer>
    </main>
  );
}

export default App;
