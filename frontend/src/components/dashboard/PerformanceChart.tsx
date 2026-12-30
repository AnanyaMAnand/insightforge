import {
  ResponsiveContainer,
  LineChart,
  Line,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip
} from "recharts";

import type {
  PerformanceResponse
} from "../../types/analysis";

interface PerformanceChartProps {
  performance: PerformanceResponse;
}

function formatAxisValue(
  value: number
): string {

  if (Math.abs(value) >= 1_000_000) {
    return `${(
      value / 1_000_000
    ).toFixed(1)}M`;
  }

  if (Math.abs(value) >= 1_000) {
    return `${(
      value / 1_000
    ).toFixed(1)}K`;
  }

  return value.toLocaleString();
}

function formatPeriod(
  period: string
): string {

  const date = new Date(period);

  if (
    Number.isNaN(
      date.getTime()
    )
  ) {
    return period;
  }

  return date.toLocaleDateString(
    undefined,
    {
      month: "short",
      year: "2-digit"
    }
  );
}

export default function PerformanceChart({
  performance
}: PerformanceChartProps) {

  if (
    !performance.available ||
    Object.keys(
      performance.metrics
    ).length === 0
  ) {
    return (
      <div className="chart-empty">
        <strong>
          Historical performance unavailable
        </strong>

        <p>
          {performance.reason ??
            "There is not enough time-series data to construct a reliable trend."}
        </p>
      </div>
    );
  }

  const metricEntries =
    Object.entries(
      performance.metrics
    );

  const primaryMetric =
    metricEntries[0];

  if (!primaryMetric) {
    return null;
  }

  const [
    metricName,
    metricData
  ] = primaryMetric;

  const data =
    metricData.timeseries.map(
      (point) => ({
        period: point.period,
        value: point.value
      })
    );

  return (
    <div className="performance-chart">

      <div className="chart-heading">

        <div>
          <div className="chart-metric-name">
            {metricName}
          </div>

          <div className="chart-metric-description">
            Historical performance
          </div>
        </div>

        <div className="chart-current-value mono-value">
          {formatAxisValue(
            metricData.summary.current
          )}
        </div>

      </div>

      <div className="chart-wrapper">

        <ResponsiveContainer
          width="100%"
          height="100%"
        >
          <LineChart
            data={data}
            margin={{
              top: 10,
              right: 10,
              bottom: 5,
              left: 0
            }}
          >

            <CartesianGrid
              stroke="#E4E7EC"
              strokeDasharray="2 3"
              vertical={false}
            />

            <XAxis
              dataKey="period"
              tickFormatter={
                formatPeriod
              }
              tick={{
                fill: "#667085",
                fontSize: 11
              }}
              axisLine={{
                stroke: "#D0D5DD"
              }}
              tickLine={false}
              minTickGap={30}
            />

            <YAxis
              tickFormatter={
                formatAxisValue
              }
              tick={{
                fill: "#667085",
                fontSize: 11
              }}
              axisLine={false}
              tickLine={false}
              width={58}
            />

            <Tooltip
              contentStyle={{
                border:
                  "1px solid #E4E7EC",
                borderRadius: "6px",
                boxShadow:
                  "0 4px 12px rgba(16,24,40,0.08)",
                fontSize: "12px"
              }}
              labelFormatter={
                formatPeriod
              }
              formatter={(
                value
              ) => [
                Number(value).toLocaleString(
                  undefined,
                  {
                    maximumFractionDigits: 2
                  }
                ),
                metricName
              ]}
            />

            <Line
              type="monotone"
              dataKey="value"
              stroke="#315F9E"
              strokeWidth={2}
              dot={false}
              activeDot={{
                r: 4,
                strokeWidth: 2,
                fill: "#FFFFFF"
              }}
            />

          </LineChart>
        </ResponsiveContainer>

      </div>

      {metricEntries.length > 1 && (
        <div className="chart-footnote">
          Showing primary metric:{" "}
          <strong>
            {metricName}
          </strong>
          {" · "}
          {metricEntries.length - 1} additional
          discovered metric
          {metricEntries.length - 1 === 1
            ? ""
            : "s"} available in Performance.
        </div>
      )}

    </div>
  );
}