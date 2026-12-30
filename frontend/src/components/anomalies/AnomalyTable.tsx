import {
  ArrowDownRight,
  ArrowUpRight,
  ChevronRight
} from "lucide-react";

import Badge from "../common/Badge";
import DataTable, {
  type DataTableColumn
} from "../common/DataTable";

import type {
  Anomaly
} from "../../types/anomaly";

interface AnomalyTableProps {
  anomalies: Anomaly[];
  selectedId?: string;
  onSelect: (
    anomaly: Anomaly
  ) => void;
}

function severityTone(
  severity: Anomaly["severity"]
) {
  switch (severity) {
    case "critical":
      return "negative";
    case "high":
      return "warning";
    case "medium":
      return "info";
    default:
      return "neutral";
  }
}

function formatValue(
  value: number
): string {
  const absolute = Math.abs(value);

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

export default function AnomalyTable({
  anomalies,
  selectedId,
  onSelect
}: AnomalyTableProps) {

  const columns:
    DataTableColumn<Anomaly>[] = [
      {
        key: "metric",
        label: "Metric",
        render: (anomaly) => (
          <div className="anomaly-table-metric">
            <strong>
              {anomaly.metric}
            </strong>

            <span>
              {anomaly.period}
            </span>
          </div>
        )
      },

      {
        key: "severity",
        label: "Severity",
        render: (anomaly) => (
          <Badge
            tone={severityTone(
              anomaly.severity
            )}
          >
            {anomaly.severity}
          </Badge>
        )
      },

      {
        key: "actual_value",
        label: "Actual",
        align: "right",
        render: (anomaly) => (
          <span className="mono-value">
            {formatValue(
              anomaly.actual_value
            )}
          </span>
        )
      },

      {
        key: "expected_value",
        label: "Expected",
        align: "right",
        render: (anomaly) => (
          <span className="mono-value">
            {formatValue(
              anomaly.expected_value
            )}
          </span>
        )
      },

      {
        key: "deviation_percent",
        label: "Deviation",
        align: "right",
        render: (anomaly) => {
          const negative =
            anomaly.deviation_percent < 0;

          return (
            <span
              className={
                negative
                  ? "text-negative mono-value"
                  : "text-positive mono-value"
              }
            >
              {negative ? "" : "+"}
              {anomaly.deviation_percent.toFixed(
                1
              )}
              %
            </span>
          );
        }
      },

      {
        key: "confidence",
        label: "Confidence",
        align: "right",
        render: (anomaly) => (
          <span className="mono-value">
            {(
              anomaly.confidence * 100
            ).toFixed(0)}
            %
          </span>
        )
      },

      {
        key: "action",
        label: "",
        align: "right",
        render: (anomaly) => (
          <button
            className="anomaly-select-button"
            onClick={() =>
              onSelect(anomaly)
            }
            aria-label={`Investigate ${anomaly.metric} anomaly`}
          >
            <ChevronRight
              size={16}
            />
          </button>
        )
      }
    ];

  return (
    <div
      className={
        selectedId
          ? "anomaly-table anomaly-table--selection"
          : "anomaly-table"
      }
    >
      <DataTable
        columns={columns}
        rows={anomalies}
        rowKey={(row) =>
          row.id
        }
      />

      {selectedId && (
        <div className="anomaly-table-selection-note">
          Selected anomaly is highlighted
          in the investigation panel.
        </div>
      )}
    </div>
  );
}