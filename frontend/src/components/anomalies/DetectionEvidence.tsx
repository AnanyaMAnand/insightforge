import {
  Check,
  CircleHelp
} from "lucide-react";

import type {
  Anomaly
} from "../../types/anomaly";

interface DetectionEvidenceProps {
  anomaly: Anomaly;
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

export default function DetectionEvidence({
  anomaly
}: DetectionEvidenceProps) {

  return (
    <section className="evidence-section">

      <div className="section-header">
        <div>
          <h3 className="section-title">
            Why was this flagged?
          </h3>

          <div className="section-subtitle">
            Independent statistical evidence
            supporting the anomaly classification.
          </div>
        </div>

        <CircleHelp
          size={16}
          color="var(--color-slate-400)"
        />
      </div>

      <div className="evidence-grid">

        <div className="evidence-metric">
          <span>
            Actual
          </span>

          <strong className="mono-value">
            {formatValue(
              anomaly.actual_value
            )}
          </strong>
        </div>

        <div className="evidence-metric">
          <span>
            Expected
          </span>

          <strong className="mono-value">
            {formatValue(
              anomaly.expected_value
            )}
          </strong>
        </div>

        <div className="evidence-metric">
          <span>
            Deviation
          </span>

          <strong
            className={
              anomaly.deviation_percent < 0
                ? "text-negative mono-value"
                : "text-positive mono-value"
            }
          >
            {anomaly.deviation_percent > 0
              ? "+"
              : ""}
            {anomaly.deviation_percent.toFixed(
              1
            )}
            %
          </strong>
        </div>

        <div className="evidence-metric">
          <span>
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

      <div className="detection-methods">

        <div className="detection-methods__heading">
          Detection methods
        </div>

        <div className="detection-method-list">

          {anomaly.detection_methods.map(
            (method) => (
              <div
                className="detection-method"
                key={method}
              >
                <Check
                  size={14}
                />

                <span>
                  {method}
                </span>
              </div>
            )
          )}

        </div>

      </div>

    </section>
  );
}