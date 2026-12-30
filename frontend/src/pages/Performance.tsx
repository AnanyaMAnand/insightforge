import {
  TrendingUp
} from "lucide-react";

import {
  useCurrentDataset
} from "../hooks/useDataset";

import {
  usePerformance
} from "../hooks/useAnalysis";

import PerformanceChart
  from "../components/dashboard/PerformanceChart";

import LoadingState
  from "../components/common/LoadingState";

import ErrorState
  from "../components/common/ErrorState";

import EmptyState
  from "../components/common/EmptyState";

export default function Performance() {

  const datasets = useCurrentDataset();
  const dataset = datasets.dataset;

  const performance =
    usePerformance(
      dataset?.id
    );

  if (
    datasets.isLoading ||
    performance.isLoading
  ) {
    return (
      <LoadingState
        message="Analyzing historical performance..."
      />
    );
  }

  if (
    datasets.isError ||
    performance.isError
  ) {
    const error =
      datasets.error ??
      performance.error;

    return (
      <ErrorState
        message={
          error?.message ??
          "Performance data could not be loaded."
        }
      />
    );
  }

  if (!dataset) {
    return (
      <EmptyState
        title="No dataset loaded"
        description="Upload a workbook to begin performance analysis."
      />
    );
  }

  if (!performance.data) {
    return (
      <EmptyState
        title="Performance unavailable"
        description="Run an analysis with sufficient historical observations to view trends."
      />
    );
  }

  return (
    <div>

      <div className="page-introduction">

        <div className="page-introduction__icon">
          <TrendingUp size={18} />
        </div>

        <div>
          <h1 className="page-title">
            Performance
          </h1>

          <p className="page-description">
            Explore discovered business metrics
            and their historical movement.
          </p>
        </div>

      </div>

      <section className="section">

        <div className="surface">

          <PerformanceChart
            performance={
              performance.data
            }
          />

        </div>

      </section>

      <section className="section">

        <div className="metric-overview-grid">

          {Object.entries(
            performance.data.metrics
          ).map(
            ([name, metric]) => (
              <div
                className="metric-overview"
                key={name}
              >

                <span>
                  {name}
                </span>

                <strong className="mono-value">
                  {metric.summary.current.toLocaleString(
                    undefined,
                    {
                      maximumFractionDigits: 2
                    }
                  )}
                </strong>

                <small>
                  {metric.summary.change_percent ===
                  null
                    ? "No baseline"
                    : `${metric.summary.change_percent > 0 ? "+" : ""}${metric.summary.change_percent.toFixed(1)}% vs previous period`}
                </small>

              </div>
            )
          )}

        </div>

      </section>

    </div>
  );
}