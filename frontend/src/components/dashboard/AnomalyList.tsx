import {
  AlertTriangle,
  ArrowDownRight,
  ArrowUpRight
} from "lucide-react";

import {
  Link
} from "react-router-dom";

import Badge from "../common/Badge";

import type {
  Anomaly
} from "../../types/anomaly";

interface AnomalyListProps {
  anomalies: Anomaly[];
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

export default function AnomalyList({
  anomalies
}: AnomalyListProps) {

  const visible =
    anomalies
      .filter(
        (anomaly) =>
          anomaly.severity ===
            "critical" ||
          anomaly.severity === "high"
      )
      .slice(0, 5);

  if (visible.length === 0) {
    return (
      <div className="anomaly-empty">
        <div className="anomaly-empty__icon">
          <AlertTriangle size={18} />
        </div>

        <div>
          <strong>
            No critical anomalies
          </strong>

          <p>
            No high or critical deviations
            were detected in the latest
            analysis.
          </p>
        </div>
      </div>
    );
  }

  return (
    <div className="anomaly-list">

      {visible.map(
        (anomaly) => {

          const negative =
            anomaly.deviation_percent < 0;

          return (
            <Link
              key={anomaly.id}
              to={`/anomalies?selected=${anomaly.id}`}
              className="anomaly-row"
            >

              <div className="anomaly-direction">
                {negative ? (
                  <ArrowDownRight
                    size={16}
                  />
                ) : (
                  <ArrowUpRight
                    size={16}
                  />
                )}
              </div>

              <div className="anomaly-main">

                <div className="anomaly-title-row">

                  <strong>
                    {anomaly.metric}
                  </strong>

                  <Badge
                    tone={severityTone(
                      anomaly.severity
                    )}
                  >
                    {anomaly.severity}
                  </Badge>

                </div>

                <div className="anomaly-meta">

                  <span>
                    {anomaly.period}
                  </span>

                  <span>
                    {anomaly.deviation_percent > 0
                      ? "+"
                      : ""}
                    {anomaly.deviation_percent.toFixed(
                      1
                    )}
                    %
                  </span>

                  <span>
                    Impact{" "}
                    {anomaly.business_impact.toLocaleString(
                      undefined,
                      {
                        maximumFractionDigits: 0
                      }
                    )}
                  </span>

                </div>

              </div>

              <div className="anomaly-confidence">
                {(
                  anomaly.confidence * 100
                ).toFixed(0)}
                %
              </div>

            </Link>
          );
        }
      )}

    </div>
  );
}