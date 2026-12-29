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

function WeeklyAnalytics({ weeklyTrends = [] }) {
  const weeklyData = useMemo(
    () =>
      weeklyTrends.map((item) => ({
        developer: item.developer_id,
        week: item.week_start,
        codingHours: Number(item.coding_hours ?? 0),
        commits: Number(item.commit_count ?? 0),
        focus: Number(item.focus_ratio_percent ?? 0),
        codingChange:
          item.coding_hours_change_percent == null
            ? null
            : Number(item.coding_hours_change_percent),
      })),
    [weeklyTrends]
  );

  const developers = useMemo(
    () => [...new Set(weeklyData.map((item) => item.developer))],
    [weeklyData]
  );

  const weeks = useMemo(
    () => [...new Set(weeklyData.map((item) => item.week))].sort(),
    [weeklyData]
  );

  const [selectedDeveloper, setSelectedDeveloper] = useState("DEV001");

  const activeDeveloper = developers.includes(selectedDeveloper)
    ? selectedDeveloper
    : developers[0] ?? "";

  const selectedData = useMemo(
    () =>
      weeklyData
        .filter((item) => item.developer === activeDeveloper)
        .sort((a, b) => a.week.localeCompare(b.week)),
    [weeklyData, activeDeveloper]
  );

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

  return (
    <section className="weekly-analytics-section" aria-labelledby="weekly-title">
      <div className="section-heading weekly-heading">
        <div>
          <h2 id="weekly-title">Weekly Productivity Analytics</h2>
          <p>Calendar-week trends and developer performance comparisons</p>
        </div>
        <span className="preview-tag">LIVE API DATA</span>
      </div>

      {weeklyData.length === 0 ? (
        <Card className="chart-card">
          <Text>No weekly analytics data is currently available.</Text>
        </Card>
      ) : (
        <>
          <div className="weekly-filter">
            <label htmlFor="weekly-developer">Select developer</label>
            <select
              id="weekly-developer"
              value={activeDeveloper}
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
                {latest?.codingChange != null
                  ? `${latest.codingChange > 0 ? "+" : ""}${latest.codingChange.toFixed(2)}%`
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
              Weekly productivity values are loaded from the dashboard API.
            </p>
          </Card>
        </>
      )}
    </section>
  );
}

export default WeeklyAnalytics;
