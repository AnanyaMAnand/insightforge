import {
  AlertTriangle,
  CheckCircle2,
  Database,
  FileWarning
} from "lucide-react";

import type {
  DataQualityResponse
} from "../../types/dataset";

interface QualityOverviewProps {
  quality: DataQualityResponse;
}

export default function QualityOverview({
  quality
}: QualityOverviewProps) {

  const score =
    quality.quality_score;

  const scoreClass =
    score >= 95
      ? "quality-score--good"
      : score >= 80
        ? "quality-score--watch"
        : "quality-score--risk";

  return (
    <div className="quality-overview">

      <div
        className={[
          "quality-score",
          scoreClass
        ].join(" ")}
      >

        <div className="quality-score__value mono-value">
          {score.toFixed(1)}
        </div>

        <div className="quality-score__label">
          Data quality
        </div>

      </div>

      <div className="quality-stat-grid">

        <div className="quality-stat">
          <Database size={15} />

          <div>
            <span>
              Rows
            </span>

            <strong className="mono-value">
              {quality.row_count.toLocaleString()}
            </strong>
          </div>
        </div>

        <div className="quality-stat">
          <Database size={15} />

          <div>
            <span>
              Columns
            </span>

            <strong className="mono-value">
              {quality.column_count}
            </strong>
          </div>
        </div>

        <div className="quality-stat">
          <AlertTriangle size={15} />

          <div>
            <span>
              Missing values
            </span>

            <strong className="mono-value">
              {quality.missing_values.toLocaleString()}
            </strong>
          </div>
        </div>

        <div className="quality-stat">
          <FileWarning size={15} />

          <div>
            <span>
              Duplicates
            </span>

            <strong className="mono-value">
              {quality.duplicate_rows.toLocaleString()}
            </strong>
          </div>
        </div>

        <div className="quality-stat">
          <AlertTriangle size={15} />

          <div>
            <span>
              Invalid dates
            </span>

            <strong className="mono-value">
              {quality.invalid_dates}
            </strong>
          </div>
        </div>

        <div className="quality-stat">
          <CheckCircle2 size={15} />

          <div>
            <span>
              Type issues
            </span>

            <strong className="mono-value">
              {quality.type_issues}
            </strong>
          </div>
        </div>

      </div>

    </div>
  );
}