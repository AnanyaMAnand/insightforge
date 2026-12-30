import {
  ArrowDownRight,
  ArrowUpRight,
  Minus
} from "lucide-react";

import type {
  OverviewResponse
} from "../../types/analysis";

interface KPIGridProps {
  kpis: OverviewResponse["kpis"];
}

function formatValue(
  value: number
): string {
  const absolute = Math.abs(value);

  if (absolute >= 1_000_000_000) {
    return `${(value / 1_000_000_000).toFixed(2)}B`;
  }

  if (absolute >= 1_000_000) {
    return `${(value / 1_000_000).toFixed(2)}M`;
  }

  if (absolute >= 1_000) {
    return `${(value / 1_000).toFixed(1)}K`;
  }

  return value.toLocaleString(
    undefined,
    {
      maximumFractionDigits: 2
    }
  );
}

function changeClass(
  change: number | null
): string {
  if (change === null) {
    return "kpi-change kpi-change--neutral";
  }

  if (change > 0) {
    return "kpi-change kpi-change--positive";
  }

  if (change < 0) {
    return "kpi-change kpi-change--negative";
  }

  return "kpi-change kpi-change--neutral";
}

export default function KPIGrid({
  kpis
}: KPIGridProps) {

  return (
    <div className="kpi-grid">

      {kpis.map((kpi) => {

        const change =
          kpi.change_percent;

        const Icon =
          change === null ||
          change === 0
            ? Minus
            : change > 0
              ? ArrowUpRight
              : ArrowDownRight;

        return (
          <section
            className="kpi-block"
            key={kpi.metric}
          >

            <div className="kpi-label">
              {kpi.metric}
            </div>

            <div className="kpi-value mono-value">
              {formatValue(
                kpi.current
              )}
            </div>

            <div
              className={changeClass(
                change
              )}
            >
              <Icon size={13} />

              {change === null
                ? "No baseline"
                : `${Math.abs(change).toFixed(1)}%`}
            </div>

            <div className="kpi-baseline">
              {change === null
                ? "Historical comparison unavailable"
                : "vs previous comparable period"}
            </div>

          </section>
        );
      })}

    </div>
  );
}