import { useMemo, useState } from "react";
import {
  AreaChart,
  BarChart,
  Card,
  Metric,
  Text,
  Title,
} from "@tremor/react";
import "./WeeklyAnalytics.css";

// ClickHouse weekly-view preview snapshot validated on Day 11.
const weeklyData = [
  { developer: "DEV001", week: "Dec 07", codingHours: 0.45, commits: 2, focus: 100 },
  { developer: "DEV002", week: "Dec 07", codingHours: 0, commits: 0, focus: 0 },
  { developer: "DEV003", week: "Dec 07", codingHours: 0, commits: 2, focus: 0 },
  { developer: "DEV004", week: "Dec 07", codingHours: 0, commits: 1, focus: 0 },
  { developer: "DEV005", week: "Dec 07", codingHours: 0.42, commits: 1, focus: 100 },
  { developer: "DEV001", week: "Dec 14", codingHours: 1.51, commits: 3, focus: 92.56 },
  { developer: "DEV002", week: "Dec 14", codingHours: 1.26, commits: 0, focus: 100 },
  { developer: "DEV004", week: "Dec 14", codingHours: 0, commits: 0, focus: 0 },
  { developer: "DEV005", week: "Dec 14", codingHours: 0, commits: 0, focus: 0 },
  { developer: "DEV001", week: "Dec 21", codingHours: 0.99, commits: 3, focus: 93.11 },
];

const weeklyChanges = [
  { developer: "DEV001", week: "Dec 14", codingChange: 235.56 },
  { developer: "DEV001", week: "Dec 21", codingChange: -34.44 },
];

const weeks = ["Dec 07", "Dec 14", "Dec 21"];

function WeeklyAnalytics() {
  const [selectedDeveloper, setSelectedDeveloper] = useState("DEV001");

  const developers = [...new Set(weeklyData.map((item) => item.developer))];

  const selectedData = useMemo(
    () =>
      weeklyData
        .filter((item) => item.developer === selectedDeveloper)
        .sort((a, b) => weeks.indexOf(a.week) - weeks.indexOf(b.week)),
    [selectedDeveloper]
  );

  // Group weekly coding hours by developer for easier comparison.
  const comparisonData = developers.map((developer) => {
    const row = { developer };

    weeks.forEach((week) => {
      const record = weeklyData.find(
        (item) => item.developer === developer && item.week === week
      );

      row[week] = record?.codingHours ?? 0;
    });

    return row;
  });

  const latest = selectedData[selectedData.length - 1];
  const previous = selectedData[selectedData.length - 2];

  const latestChange = weeklyChanges.find(
    (item) =>
      item.developer === selectedDeveloper &&
      item.week === latest?.week
  );

  return (
    <section className="weekly-analytics-section" aria-labelledby="weekly-title">
      <div className="section-heading weekly-heading">
        <div>
          <h2 id="weekly-title">Weekly Productivity Analytics</h2>
          <p>Calendar-week trends and developer performance comparisons</p>
        </div>
        <span className="preview-tag">DAY 11 · CLICKHOUSE PREVIEW</span>
      </div>

      <div className="weekly-filter">
        <label htmlFor="weekly-developer">Select developer</label>
        <select
          id="weekly-developer"
          value={selectedDeveloper}
          onChange={(event) => setSelectedDeveloper(event.target.value)}
        >
          {developers.map((developer) => (
            <option key={developer} value={developer}>
              {developer}
            </option>
          ))}
        </select>
      </div>

      <div className="weekly-metrics-grid">
        <Card className="weekly-metric-card">
          <Text>Latest coding hours</Text>
          <Metric>{latest?.codingHours.toFixed(2) ?? "—"} hrs</Metric>
          <Text>Week starting {latest?.week ?? "—"}</Text>
        </Card>

        <Card className="weekly-metric-card">
          <Text>Latest focus ratio</Text>
          <Metric>{latest ? `${latest.focus.toFixed(2)}%` : "—"}</Metric>
          <Text>Uninterrupted coding percentage</Text>
        </Card>

        <Card className="weekly-metric-card">
          <Text>Week-over-week coding change</Text>
          <Metric>
            {latestChange
              ? `${latestChange.codingChange > 0 ? "+" : ""}${latestChange.codingChange.toFixed(2)}%`
              : "—"}
          </Metric>
          <Text>
            {previous
              ? `Compared with ${previous.week}`
              : "No previous week available"}
          </Text>
        </Card>
      </div>

      <div className="weekly-chart-grid">
        <Card className="chart-card">
          <div className="card-heading">
            <Title>Weekly Coding Hours</Title>
            <Text>Selected developer's recorded coding duration</Text>
          </div>
          <AreaChart
            className="chart"
            data={selectedData}
            index="week"
            categories={["codingHours"]}
            colors={["blue"]}
            valueFormatter={(value) => `${value} hrs`}
            showLegend={false}
            showGridLines={true}
          />
        </Card>

        <Card className="chart-card">
          <div className="card-heading">
            <Title>Weekly Focus Ratio</Title>
            <Text>Uninterrupted coding time as a percentage</Text>
          </div>
          <AreaChart
            className="chart"
            data={selectedData}
            index="week"
            categories={["focus"]}
            colors={["emerald"]}
            valueFormatter={(value) => `${value}%`}
            showLegend={false}
            showGridLines={true}
            minValue={0}
            maxValue={100}
          />
        </Card>
      </div>

      <Card className="chart-card weekly-comparison-card">
        <div className="card-heading">
          <Title>Developer Weekly Coding Comparison</Title>
          <Text>Compare coding hours across developers and calendar weeks</Text>
        </div>
        <BarChart
          className="chart"
          data={comparisonData}
          index="developer"
          categories={weeks}
          colors={["blue", "violet", "emerald"]}
          valueFormatter={(value) => `${value} hrs`}
          showLegend={true}
          showGridLines={true}
        />
      </Card>

      <Card className="classification-table-card weekly-table-card">
        <Title>Weekly Productivity Details</Title>
        <div className="flow-table-wrapper">
          <table className="flow-table">
            <thead>
              <tr>
                <th>Week</th>
                <th>Coding Hours</th>
                <th>Commits</th>
                <th>Focus Ratio</th>
              </tr>
            </thead>
            <tbody>
              {selectedData.map((item) => (
                <tr key={`${item.developer}-${item.week}`}>
                  <td>{item.week}</td>
                  <td>{item.codingHours.toFixed(2)}</td>
                  <td>{item.commits}</td>
                  <td>{item.focus.toFixed(2)}%</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
        <p className="flow-note">
          Preview snapshot from the validated ClickHouse weekly productivity
          view. Only available developer-week records are displayed.
        </p>
      </Card>
    </section>
  );
}

export default WeeklyAnalytics;
