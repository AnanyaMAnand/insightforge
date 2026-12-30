import {
  ArrowDownRight,
  ArrowUpRight,
  BriefcaseBusiness,
  CheckCircle2,
  Clock3,
  Crosshair,
  Layers3
} from "lucide-react";

import Badge from "../common/Badge";

import AnomalyFingerprint
  from "./AnomalyFingerprint";

import DetectionEvidence
  from "./DetectionEvidence";

import AnomalyTimeline
  from "./AnomalyTimeline";

import type {
  Anomaly,
  AnomalyHistoryItem
} from "../../types/anomaly";

interface AnomalyDetailProps {
  anomaly: Anomaly;
  history?: AnomalyHistoryItem[];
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

  const absolute =
    Math.abs(value);

  if (absolute >= 1_000_000) {
    return `${(
      value / 1_000_000
    ).toFixed(2)}M`;
  }

  if (absolute >= 1_000) {
    return `${(
      value / 1_000
    ).toFixed(1)}K`;
  }

  return value.toLocaleString(
    undefined,
    {
      maximumFractionDigits: 2
    }
  );
}

export default function AnomalyDetail({
  anomaly,
  history = []
}: AnomalyDetailProps) {

  const negative =
    anomaly.deviation_percent < 0;

  return (
    <div className="investigation">

      {/* Investigation heading */}

      <div className="investigation-heading">

        <div className="investigation-heading__main">

          <div className="investigation-heading__eyebrow">
            ANOMALY INVESTIGATION
          </div>

          <div className="investigation-heading__title">

            <div
              className={
                negative
                  ? "investigation-direction investigation-direction--down"
                  : "investigation-direction investigation-direction--up"
              }
            >
              {negative ? (
                <ArrowDownRight
                  size={20}
                />
              ) : (
                <ArrowUpRight
                  size={20}
                />
              )}
            </div>

            <div>

              <h2>
                {anomaly.metric}
              </h2>

              <div className="investigation-period">
                {anomaly.period}
              </div>

            </div>

          </div>

        </div>

        <div className="investigation-heading__status">

          <Badge
            tone={severityTone(
              anomaly.severity
            )}
          >
            {anomaly.severity}
          </Badge>

          <Badge tone="neutral">
            {anomaly.memory_status}
          </Badge>

        </div>

      </div>

      {/* Summary facts */}

      <div className="investigation-facts">

        <div className="investigation-fact">

          <span>
            <Crosshair size={13} />
            Actual
          </span>

          <strong className="mono-value">
            {formatValue(
              anomaly.actual_value
            )}
          </strong>

        </div>

        <div className="investigation-fact">

          <span>
            <Clock3 size={13} />
            Expected
          </span>

          <strong className="mono-value">
            {formatValue(
              anomaly.expected_value
            )}
          </strong>

        </div>

        <div className="investigation-fact">

          <span>
            <Layers3 size={13} />
            Deviation
          </span>

          <strong
            className={
              negative
                ? "text-negative mono-value"
                : "text-positive mono-value"
            }
          >
            {negative
              ? ""
              : "+"}
            {anomaly.deviation_percent.toFixed(
              1
            )}
            %
          </strong>

        </div>

        <div className="investigation-fact">

          <span>
            <BriefcaseBusiness size={13} />
            Estimated impact
          </span>

          <strong className="mono-value">
            {formatValue(
              anomaly.business_impact
            )}
          </strong>

        </div>

        <div className="investigation-fact">

          <span>
            <CheckCircle2 size={13} />
            Confidence
          </span>

          <strong className="mono-value">
            {(
              anomaly.confidence * 100
            ).toFixed(0)}
            %
          </strong>

        </div>

      </div>

      {/* Fingerprint */}

      <AnomalyFingerprint
        anomaly={anomaly}
      />

      {/* Evidence */}

      <DetectionEvidence
        anomaly={anomaly}
      />

      {/* Root cause */}

      <section className="root-cause-summary">

        <div className="section-header">

          <div>
            <h3 className="section-title">
              Root-cause evidence
            </h3>

            <div className="section-subtitle">
              Contributors ranked by calculated
              business contribution.
            </div>
          </div>

        </div>

        {anomaly.contributors.length === 0 ? (
          <div className="root-cause-empty">
            No dimensional contributors could
            be established from the available
            data.
          </div>
        ) : (
          <div className="contributor-list">

            {anomaly.contributors
              .slice(0, 6)
              .map(
                (contributor) => {

                  const percentage =
                    Math.max(
                      0,
                      Math.min(
                        100,
                        contributor.contribution *
                          100
                      )
                    );

                  return (
                    <div
                      className="contributor-row"
                      key={[
                        contributor.dimension,
                        contributor.dimension_value
                      ].join("-")}
                    >

                      <div className="contributor-rank">
                        {contributor.rank}
                      </div>

                      <div className="contributor-main">

                        <div className="contributor-label">

                          <strong>
                            {
                              contributor.dimension_value
                            }
                          </strong>

                          <span>
                            {
                              contributor.dimension
                            }
                          </span>

                        </div>

                        <div className="contributor-track">
                          <div
                            className="contributor-fill"
                            style={{
                              width: `${percentage}%`
                            }}
                          />
                        </div>

                      </div>

                      <div className="contributor-percent mono-value">
                        {percentage.toFixed(0)}
                        %
                      </div>

                    </div>
                  );
                }
              )}

          </div>
        )}

        {anomaly.root_cause_explanation && (
          <div className="root-cause-explanation">

            <div className="root-cause-explanation__label">
              ANALYST EXPLANATION
            </div>

            <p>
              {anomaly.root_cause_explanation}
            </p>

          </div>
        )}

      </section>

      {/* Historical memory */}

      <section className="history-section">

        <div className="section-header">

          <div>
            <h3 className="section-title">
              Anomaly memory
            </h3>

            <div className="section-subtitle">
              Historical events related to this
              anomaly fingerprint.
            </div>
          </div>

          {history.length > 0 && (
            <Badge tone="info">
              {history.length} related events
            </Badge>
          )}

        </div>

        <div className="surface">

          <AnomalyTimeline
            items={history}
          />

        </div>

      </section>

    </div>
  );
}