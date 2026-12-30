import {
  ArrowRight,
  CheckCircle2
} from "lucide-react";

interface ExecutiveSummaryProps {
  summary: string | null;
  recommendations: Array<{
    text: string;
    priority: string;
  }>;
}

export default function ExecutiveSummary({
  summary,
  recommendations
}: ExecutiveSummaryProps) {

  return (
    <div className="executive-summary">

      <div className="executive-summary__main">

        <div className="executive-summary__label">
          EXECUTIVE SUMMARY
        </div>

        <p className="executive-summary__text">
          {summary ??
            "No executive summary is available yet. Run an analysis to generate evidence-based business commentary."}
        </p>

      </div>

      <div className="executive-summary__recommendations">

        <div className="recommendation-heading">
          Recommended investigation
        </div>

        {recommendations.length === 0 ? (
          <div className="recommendation-empty">
            <CheckCircle2 size={15} />

            <span>
              No additional actions were
              generated from the current evidence.
            </span>
          </div>
        ) : (
          <div className="recommendation-list">

            {recommendations
              .slice(0, 4)
              .map(
                (
                  recommendation,
                  index
                ) => (
                  <div
                    className="recommendation-row"
                    key={`${recommendation.text}-${index}`}
                  >
                    <ArrowRight
                      size={14}
                    />

                    <span>
                      {recommendation.text}
                    </span>
                  </div>
                )
              )}

          </div>
        )}

      </div>

    </div>
  );
}