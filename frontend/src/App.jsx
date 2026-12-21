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

const metrics = [
  {
    label: "Total Developer Events",
    value: "52",
    description: "Events stored in ClickHouse",
    icon: "EV",
    category: "Data Volume",
    style: "metric-blue",
  },
  {
    label: "Total Coding Duration",
    value: "5.6 hrs",
    description: "Recorded coding activity",
    icon: "CD",
    category: "Productivity",
    style: "metric-green",
  },
  {
    label: "Average Focus Time",
    value: "52 min",
    description: "Average uninterrupted session",
    icon: "FO",
    category: "Focus",
    style: "metric-purple",
  },
  {
    label: "Context Switches",
    value: "7",
    description: "Detected context changes",
    icon: "CS",
    category: "Interruptions",
    style: "metric-orange",
  },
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

function App() {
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
          <span>Dashboard Preview</span>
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
          Sample Data · This Week
        </div>
      </section>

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
        <span>CogniStream · Developer Productivity Analytics</span>
        <span>Dashboard prototype · Sample data</span>
      </footer>
    </main>
  );
}

export default App;
