import {
  AlertTriangle,
  CalendarDays,
  MapPin,
  Target,
  TrendingDown,
  TrendingUp
} from "lucide-react";

import type {
  Anomaly
} from "../../types/anomaly";

interface AnomalyFingerprintProps {
  anomaly: Anomaly;
}

function formatImpact(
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

export default function AnomalyFingerprint({
  anomaly
}: AnomalyFingerprintProps) {

  const negative =
    anomaly.deviation_percent < 0;

  return (
    <section className="fingerprint">

      <div className="fingerprint-header">

        <div>
          <div className="fingerprint-kicker">
            ANOMALY FINGERPRINT
          </div>

          <h3>
            Structured description of the event
          </h3>
        </div>

        <div
          className={
            negative
              ? "fingerprint-direction fingerprint-direction--down"
              : "fingerprint-direction fingerprint-direction--up"
          }
        >
          {negative ? (
            <TrendingDown size={16} />
          ) : (
            <TrendingUp size={16} />
          )}
        </div>

      </div>

      <div className="fingerprint-grid">

        <div className="fingerprint-item">
          <span>
            <Target size={13} />
            WHAT HAPPENED
          </span>

          <strong>
            {anomaly.metric}{" "}
            {negative
              ? "declined"
              : "increased"}{" "}
            by{" "}
            {Math.abs(
              anomaly.deviation_percent
            ).toFixed(1)}
            %
          </strong>
        </div>

        <div className="fingerprint-item">
          <span>
            <CalendarDays size={13} />
            WHEN
          </span>

          <strong>
            {anomaly.period}
          </strong>
        </div>

        <div className="fingerprint-item">
          <span>
            <MapPin size={13} />
            WHERE
          </span>

          <strong>
            {anomaly.contributors[0]
              ? `${anomaly.contributors[0].dimension_value}`
              : "Dimension unavailable"}
          </strong>

          {anomaly.contributors[0] && (
            <small>
              {anomaly.contributors[0].dimension}
            </small>
          )}
        </div>

        <div className="fingerprint-item">
          <span>
            <TrendingDown size={13} />
            PRIMARY DRIVER
          </span>

          <strong>
            {anomaly.contributors[0]
              ? anomaly.contributors[0]
                  .dimension_value
              : "Not established"}
          </strong>

          {anomaly.contributors[0] && (
            <small>
              {(
                anomaly.contributors[0]
                  .contribution * 100
              ).toFixed(0)}
              % contribution
            </small>
          )}
        </div>

        <div className="fingerprint-item">
          <span>
            <AlertTriangle size={13} />
            BUSINESS IMPACT
          </span>

          <strong className="mono-value">
            {formatImpact(
              anomaly.business_impact
            )}
          </strong>
        </div>

        <div className="fingerprint-item">
          <span>
            <Target size={13} />
            CONFIDENCE
          </span>

          <strong className="mono-value">
            {(
              anomaly.confidence * 100
            ).toFixed(0)}
            %
          </strong>
        </div>

      </div>

    </section>
  );
}