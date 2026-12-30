import {
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer
} from "recharts";

import type {
  RootCauseContribution
} from "../../types/analysis";

interface ContributionChartProps {
  contributors: RootCauseContribution[];
}

export default function ContributionChart({
  contributors
}: ContributionChartProps) {

  const data = contributors
    .slice(0, 8)
    .map((item) => ({
      name: item.dimension_value,
      contribution:
        Number(
          (
            item.contribution * 100
          ).toFixed(1)
        ),
      dimension:
        item.dimension
    }));

  if (data.length === 0) {
    return (
      <div className="chart-empty">
        <strong>
          No contributors identified
        </strong>

        <p>
          There is insufficient dimensional
          evidence to rank potential drivers.
        </p>
      </div>
    );
  }

  return (
    <div className="root-cause-chart">

      <ResponsiveContainer
        width="100%"
        height={320}
      >
        <BarChart
          data={data}
          layout="vertical"
          margin={{
            top: 5,
            right: 25,
            bottom: 5,
            left: 10
          }}
        >

          <CartesianGrid
            stroke="#E4E7EC"
            strokeDasharray="2 3"
            horizontal={false}
          />

          <XAxis
            type="number"
            domain={[0, 100]}
            tick={{
              fill: "#667085",
              fontSize: 11
            }}
            tickFormatter={(value) =>
              `${value}%`
            }
            axisLine={{
              stroke: "#D0D5DD"
            }}
            tickLine={false}
          />

          <YAxis
            type="category"
            dataKey="name"
            width={115}
            tick={{
              fill: "#475467",
              fontSize: 11
            }}
            axisLine={false}
            tickLine={false}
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
            formatter={(value) => [
              `${Number(value).toFixed(1)}%`,
              "Contribution"
            ]}
          />

          <Bar
            dataKey="contribution"
            fill="#315F9E"
            radius={[0, 2, 2, 0]}
            barSize={18}
          />

        </BarChart>
      </ResponsiveContainer>

    </div>
  );
}