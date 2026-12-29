import { useEffect, useState } from "react";
import { getDashboardOverview } from "./services/dashboardService";
import {
  AreaChart,
  BarChart,
  Card,
  DonutChart,
  Metric,
  Text,
  Title,
} from "@tremor/react";

import "./App.css";
import WeeklyAnalytics from "./components/WeeklyAnalytics";

const weeklyFocus = [
  { day: "Mon", Focus: 5.2, Interruptions: 2.1 },
  { day: "Tue", Focus: 6.1, Interruptions: 1.8 },
  { day: "Wed", Focus: 4.5, Interruptions: 3.2 },
  { day: "Thu", Focus: 6.8, Interruptions: 1.5 },
  { day: "Fri", Focus: 5.7, Interruptions: 2.4 },
  { day: "Sat", Focus: 3.2, Interruptions: 2.8 },
  { day: "Sun", Focus: 2.5, Interruptions: 1.2 },
];

const sourceData = [
  { source: "IDE", events: 42 },
  { source: "GitHub", events: 28 },
  { source: "Slack", events: 30 },
];

const activityData = [
  { day: "Mon", Coding: 18, Slack: 12, GitHub: 8 },
  { day: "Tue", Coding: 22, Slack: 10, GitHub: 12 },
  { day: "Wed", Coding: 15, Slack: 18, GitHub: 9 },
  { day: "Thu", Coding: 25, Slack: 8, GitHub: 14 },
  { day: "Fri", Coding: 20, Slack: 13, GitHub: 11 },
];

const hourlyInterruptions = [
  { hour: "02:00", Interruptions: 1 },
  { hour: "05:00", Interruptions: 2 },
  { hour: "06:00", Interruptions: 1 },
  { hour: "10:00", Interruptions: 1 },
  { hour: "12:00", Interruptions: 4 },
  { hour: "13:00", Interruptions: 1 },
  { hour: "14:00", Interruptions: 1 },
  { hour: "21:00", Interruptions: 1 },
];

const recentActivities = [
  {
    developer: "DEV001",
    activity: "Completed coding session",
    source: "IDE",
    time: "09:30 AM",
    status: "Focused",
  },
  {
    developer: "DEV002",
    activity: "Received Slack notification",
    source: "SLACK",
    time: "10:15 AM",
    status: "Interrupted",
  },
  {
    developer: "DEV003",
    activity: "Created a GitHub commit",
    source: "GITHUB",
    time: "11:00 AM",
    status: "Completed",
  },
  {
    developer: "DEV001",
    activity: "Switched development task",
    source: "IDE",
    time: "11:45 AM",
    status: "Context Switch",
  },
];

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
          Sample Data ï¿½ This Week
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
            <Title>Weekly Focus vs Interruptions</Title>
            <Text>Daily developer focus hours and interrupted hours</Text>
          </div>

          <AreaChart
            className="chart"
            data={weeklyFocus}
            index="day"
            categories={["Focus", "Interruptions"]}
            colors={["emerald", "rose"]}
            valueFormatter={(value) => `${value} hrs`}
            showLegend={true}
            showGridLines={true}
          />
        </Card>

        <Card className="chart-card">
          <div className="card-heading">
            <Title>Activity by Source</Title>
            <Text>Distribution of developer events</Text>
          </div>

          <DonutChart
            className="donut-chart"
            data={sourceData}
            category="events"
            index="source"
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
              <Title>Hourly Interruption Trends</Title>
              <Text>Interruption events grouped by UTC hour</Text>
            </div>

            <BarChart
              className="chart"
              data={hourlyInterruptions}
              index="hour"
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
          <span className="preview-tag">FOCUS CLASSIFICATION PREVIEW</span>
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
            Values shown here use preview data.
          </p>
        </Card>
      </section>
      <section className="cognitive-load-section" aria-labelledby="cognitive-load-title">
        <div className="section-heading">
          <div>
            <h2 id="cognitive-load-title">Developer Cognitive Load Analytics</h2>
            <p>Interruption frequency, interruption duration and coding time lost</p>
          </div>
          <span className="preview-tag">DAY 10 PREVIEW</span>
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
          <span className="preview-tag">DAY 8 PREVIEW</span>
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
          Preview data only. Daily focus trend values shown here are for DEV001.
        </p>
      </section>

<section className="lower-grid" aria-label="Activity details">
        <Card className="chart-card">
          <div className="card-heading">
            <Title>Developer Activity</Title>
            <Text>Daily activity across different sources</Text>
          </div>

          <BarChart
            className="chart"
            data={activityData}
            index="day"
            categories={["Coding", "Slack", "GitHub"]}
            colors={["emerald", "rose", "blue"]}
            showLegend={true}
            showGridLines={true}
          />
        </Card>

        <Card className="activity-card">
          <div className="card-heading">
            <Title>Recent Developer Activity</Title>
            <Text>Latest sample events</Text>
          </div>

          <div className="activity-list">
            {recentActivities.map((item) => (
              <div
                className="activity-item"
                key={`${item.developer}-${item.activity}`}
              >
                <div className="activity-details">
                  <strong>{item.developer}</strong>
                  <span>{item.activity}</span>
                  <small>{item.source}</small>
                </div>

                <div className="activity-meta">
                  <span
                    className={`status status-${item.status
                      .toLowerCase()
                      .replaceAll(" ", "-")}`}
                  >
                    {item.status}
                  </span>
                  <small>{item.time}</small>
                </div>
              </div>
            ))}
          </div>
        </Card>
      </section>

      <footer className="dashboard-footer">
        <span>CogniStream ï¿½ Developer Productivity Analytics</span>
        <span>Connected to FastAPI - Live API data</span>
      </footer>
    </main>
  );
}

export default App;
