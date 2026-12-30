import {
  AlertCircle,
  ArrowDownRight,
  ArrowUpRight,
  Circle
} from "lucide-react";

import Badge from "../common/Badge";

import type {
  AnomalyHistoryItem
} from "../../types/anomaly";

interface AnomalyTimelineProps {
  items: AnomalyHistoryItem[];
}

function tone(
  severity: AnomalyHistoryItem["severity"]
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

export default function AnomalyTimeline({
  items
}: AnomalyTimelineProps) {

  if (items.length === 0) {
    return (
      <div className="timeline-empty">
        <Circle size={15} />

        <span>
          No historical anomaly matches were
          returned for this event.
        </span>
      </div>
    );
  }

  return (
    <div className="timeline">

      {items.map(
        (item, index) => {

          const negative =
            item.deviation_percent < 0;

          return (
            <div
              className="timeline-item"
              key={item.id}
            >

              <div className="timeline-rail">

                <div className="timeline-dot">
                  {negative ? (
                    <ArrowDownRight
                      size={12}
                    />
                  ) : (
                    <ArrowUpRight
                      size={12}
                    />
                  )}
                </div>

                {index <
                  items.length - 1 && (
                  <div className="timeline-line" />
                )}

              </div>

              <div className="timeline-content">

                <div className="timeline-content__top">

                  <div>
                    <strong>
                      {item.period}
                    </strong>

                    <span>
                      {item.metric}
                    </span>
                  </div>

                  <Badge
                    tone={tone(
                      item.severity
                    )}
                  >
                    {item.severity}
                  </Badge>

                </div>

                <div className="timeline-details">

                  <span>
                    {negative
                      ? "Decline"
                      : "Increase"}
                  </span>

                  <span className="mono-value">
                    {item.deviation_percent > 0
                      ? "+"
                      : ""}
                    {item.deviation_percent.toFixed(
                      1
                    )}
                    %
                  </span>

                  <span>
                    Impact{" "}
                    {item.business_impact.toLocaleString(
                      undefined,
                      {
                        maximumFractionDigits: 0
                      }
                    )}
                  </span>

                </div>

                <div className="timeline-status">

                  <AlertCircle
                    size={13}
                  />

                  {item.memory_status}

                </div>

              </div>

            </div>
          );
        }
      )}

    </div>
  );
}