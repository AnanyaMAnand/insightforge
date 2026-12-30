import {
  History as HistoryIcon,
  AlertTriangle
} from "lucide-react";

import {
  useCurrentDataset
} from "../hooks/useDataset";

import {
  useHistory
} from "../hooks/useAnalysis";

import Badge from "../components/common/Badge";

import LoadingState
  from "../components/common/LoadingState";

import ErrorState
  from "../components/common/ErrorState";

import EmptyState
  from "../components/common/EmptyState";

export default function History() {

  const datasets = useCurrentDataset();
  const dataset = datasets.dataset;

  const history =
    useHistory(
      dataset?.id
    );

  if (
    datasets.isLoading ||
    history.isLoading
  ) {
    return (
      <LoadingState
        message="Loading analysis history..."
      />
    );
  }

  if (
    datasets.isError ||
    history.isError
  ) {
    const error =
      datasets.error ??
      history.error;

    return (
      <ErrorState
        message={
          error?.message ??
          "Analysis history could not be loaded."
        }
      />
    );
  }

  if (!dataset) {
    return (
      <EmptyState
        title="No dataset loaded"
        description="Upload a workbook to begin building analysis history."
      />
    );
  }

  const runs =
    history.data?.history ??
    [];

  return (
    <div>

      <div className="page-introduction">

        <div className="page-introduction__icon">
          <HistoryIcon size={18} />
        </div>

        <div>
          <h1 className="page-title">
            History
          </h1>

          <p className="page-description">
            Review previous analyses and recurring
            anomaly patterns.
          </p>
        </div>

      </div>

      <section className="section">

        <div className="surface">

          <div className="panel-header">

            <div>
              <h2 className="section-title">
                Analysis runs
              </h2>

              <div className="section-subtitle">
                Historical state of the dataset.
              </div>
            </div>

          </div>

          {runs.length === 0 ? (
            <div className="history-page-empty">
              No completed analysis runs are
              available yet.
            </div>
          ) : (
            <div className="analysis-history-list">

              {runs.map(
                (run) => (
                  <div
                    className="analysis-history-row"
                    key={run.analysis_id}
                  >

                    <div className="history-date">

                      <strong>
                        {new Date(
                          run.completed_at
                        ).toLocaleDateString(
                          undefined,
                          {
                            day: "2-digit",
                            month: "short",
                            year: "numeric"
                          }
                        )}
                      </strong>

                      <span>
                        {new Date(
                          run.completed_at
                        ).toLocaleTimeString(
                          undefined,
                          {
                            hour: "2-digit",
                            minute: "2-digit"
                          }
                        )}
                      </span>

                    </div>

                    <div className="history-run-summary">

                      <strong>
                        Analysis completed
                      </strong>

                      <span>
                        {run.anomaly_count}
                        {" "}
                        anomalies detected
                      </span>

                    </div>

                    <div className="history-run-anomalies">

                      {run.anomalies
                        .slice(0, 3)
                        .map(
                          (anomaly) => (
                            <Badge
                              key={
                                anomaly.id
                              }
                              tone={
                                anomaly.severity ===
                                "critical"
                                  ? "negative"
                                  : anomaly.severity ===
                                      "high"
                                    ? "warning"
                                    : "info"
                              }
                            >
                              <AlertTriangle
                                size={11}
                              />
                              {anomaly.metric}
                            </Badge>
                          )
                        )}

                    </div>

                  </div>
                )
              )}

            </div>
          )}

        </div>

      </section>

    </div>
  );
}