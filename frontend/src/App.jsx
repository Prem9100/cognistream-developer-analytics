import {
  AreaChart,
  BarChart,
  Card,
  DonutChart,
  Flex,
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
        <div>
          <div className="brand">
            <div className="brand-icon">C</div>
            <span>CogniStream</span>
          </div>
          <p className="header-subtitle">
            Developer Flow-State & Cognitive Load Analytics
          </p>
        </div>

        <div className="header-right">
          <span className="live-indicator"></span>
          <span>Analytics Overview</span>
        </div>
      </header>

      <section className="welcome-section">
        <div>
          <p className="eyebrow">DEVELOPER ANALYTICS</p>
          <h1>Dashboard Overview</h1>
          <p className="welcome-description">
            Understand developer focus, activity and interruptions.
          </p>
        </div>

        <div className="date-label">This Week · Sample Data</div>
      </section>

      <section className="metrics-grid">
        <Card className="metric-card">
          <Text>Total Developer Sessions</Text>
          <Metric>128</Metric>
          <Text>Across all developers</Text>
        </Card>

        <Card className="metric-card">
          <Text>Total Coding Hours</Text>
          <Metric>186.5 hrs</Metric>
          <Text>Recorded IDE activity</Text>
        </Card>

        <Card className="metric-card">
          <Text>Average Focus Time</Text>
          <Metric>52 min</Metric>
          <Text>Per uninterrupted session</Text>
        </Card>

        <Card className="metric-card">
          <Text>Context Switches</Text>
          <Metric>347</Metric>
          <Text>Detected activity switches</Text>
        </Card>
      </section>

      <section className="charts-grid">
        <Card className="chart-card">
          <Title>Weekly Focus vs Interruptions</Title>
          <Text>Daily developer focus hours and interrupted hours</Text>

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
          <Title>Activity by Source</Title>
          <Text>Distribution of developer events</Text>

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

      <section className="lower-grid">
        <Card className="chart-card">
          <Title>Developer Activity</Title>
          <Text>Daily activity across different sources</Text>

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
          <Title>Recent Developer Activity</Title>
          <Text>Latest recorded events</Text>

          <div className="activity-list">
            {recentActivities.map((item, index) => (
              <div className="activity-item" key={index}>
                <div className="activity-details">
                  <strong>{item.developer}</strong>
                  <span>{item.activity}</span>
                  <small>{item.source}</small>
                </div>

                <div className="activity-meta">
                  <span className={`status status-${item.status.toLowerCase().replaceAll(" ", "-")}`}>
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
        CogniStream · Developer Productivity Analytics
        <span>Dashboard prototype · Sample data</span>
      </footer>
    </main>
  );
}

export default App;
