import {
  Activity,
  AlertCircle,
  ArrowUpRight,
  CheckCircle2
} from "lucide-react";

import {
  useNavigate
} from "react-router-dom";

import KPIGrid from "../components/dashboard/KPIGrid";
import PerformanceChart from "../components/dashboard/PerformanceChart";
import AnomalyList from "../components/dashboard/AnomalyList";
import UpDownMatrix from "../components/dashboard/UpDownMatrix";
import ExecutiveSummary from "../components/dashboard/ExecutiveSummary";

import LoadingState from "../components/common/LoadingState";
import ErrorState from "../components/common/ErrorState";
import EmptyState from "../components/common/EmptyState";
import Button from "../components/common/Button";

import {
  useCurrentDataset
} from "../hooks/useDataset";

import {
  useOverview
} from "../hooks/useAnalysis";

import {
  useAnomalies
} from "../hooks/useAnomalies";

export default function Overview() {

  const navigate =
    useNavigate();

  const datasets = useCurrentDataset();
  const dataset = datasets.dataset;

  const overview =
    useOverview(dataset?.id);

  const anomalies =
    useAnomalies(dataset?.id);

  if (datasets.isLoading) {
    return (
      <LoadingState
        message="Loading datasets..."
      />
    );
  }

  if (datasets.isError) {
    return (
      <ErrorState
        message={
          datasets.error.message
        }
        onRetry={() =>
          datasets.refetch()
        }
      />
    );
  }

  if (!dataset) {
    return (
      <EmptyState
        title="No dataset loaded"
        description="Upload an Excel workbook to begin profiling, metric discovery, anomaly detection and business analysis."
      />
    );
  }

  if (overview.isLoading) {
    return (
      <LoadingState
        message="Preparing business overview..."
      />
    );
  }

  if (overview.isError) {
    return (
      <ErrorState
        message={
          overview.error.message
        }
        onRetry={() =>
          overview.refetch()
        }
      />
    );
  }

  const data =
    overview.data;

  if (!data) {
    return (
      <EmptyState
        title="Analysis not available"
        description="Run an analysis on this dataset before opening the business overview."
      />
    );
  }

  const health =
    data.health;

  const healthTone =
    health.score >= 75
      ? "good"
      : health.score >= 50
        ? "watch"
        : "risk";

  return (
    <div>

      {/* Dataset context */}

      <div className="overview-context">

        <div className="overview-context__dataset">

          <div className="overview-context__icon">
            <Activity size={16} />
          </div>

          <div>

            <div className="overview-context__label">
              CURRENT DATASET
            </div>

            <div className="overview-context__name">
              {dataset.name ?? dataset.filename ?? "Current dataset"}
            </div>

          </div>

        </div>

        <div className="overview-context__actions">

          <Button
            size="sm"
            variant="secondary"
            onClick={() =>
              navigate(
                "/performance"
              )
            }
          >
            Explore performance
            <ArrowUpRight
              size={14}
            />
          </Button>

        </div>

      </div>

      {/* Health */}

      <section className="section">

        <div className="section-header">

          <div>
            <h2 className="section-title">
              Business health
            </h2>

            <div className="section-subtitle">
              Composite signal based on current
              performance and detected deviations.
            </div>
          </div>

          <div
            className={[
              "health-indicator",
              `health-indicator--${healthTone}`
            ].join(" ")}
          >

            {healthTone === "good" ? (
              <CheckCircle2
                size={16}
              />
            ) : (
              <AlertCircle
                size={16}
              />
            )}

            <span>
              {health.label}
            </span>

            <strong>
              {health.score}
            </strong>

          </div>

        </div>

      </section>

      {/* KPI grid */}

      <section className="section">

        <KPIGrid
          kpis={data.kpis}
        />

      </section>

      {/* Main analytical workspace */}

      <section className="section">

        <div className="overview-main-grid">

          <div className="surface chart-panel">

            <div className="panel-header">

              <div>
                <h2 className="section-title">
                  Performance trend
                </h2>

                <div className="section-subtitle">
                  Primary discovered business metric
                </div>
              </div>

              <button
                className="panel-link"
                onClick={() =>
                  navigate(
                    "/performance"
                  )
                }
              >
                View all
                <ArrowUpRight
                  size={13}
                />
              </button>

            </div>

            <PerformanceChart
              performance={
                data.performance
              }
            />

          </div>

          <div className="surface">

            <div className="panel-header">

              <div>
                <h2 className="section-title">
                  Critical anomalies
                </h2>

                <div className="section-subtitle">
                  Highest-priority deviations
                </div>
              </div>

              <button
                className="panel-link"
                onClick={() =>
                  navigate(
                    "/anomalies"
                  )
                }
              >
                Investigate
                <ArrowUpRight
                  size={13}
                />
              </button>

            </div>

            {anomalies.isLoading ? (
              <LoadingState
                message="Loading anomalies..."
              />
            ) : anomalies.isError ? (
              <ErrorState
                message={
                  anomalies.error.message
                }
              />
            ) : (
              <AnomalyList
                anomalies={
                  anomalies.data?.anomalies ??
                  []
                }
              />
            )}

          </div>

        </div>

      </section>

      {/* Up/down matrix */}

      <section className="section">

        <div className="surface">

          <div className="panel-header">

            <div>
              <h2 className="section-title">
                Up / Down matrix
              </h2>

              <div className="section-subtitle">
                Dimensional movement against
                the previous comparable period
              </div>
            </div>

            <span className="panel-meta">
              {data.up_down_matrix.length}
              {" "}signals
            </span>

          </div>

          <UpDownMatrix
            rows={
              data.up_down_matrix
            }
          />

        </div>

      </section>

      {/* Executive summary */}

      <section className="section">

        <ExecutiveSummary
          summary={data.summary}
          recommendations={
            data.recommendations
          }
        />

      </section>

    </div>
  );
}
