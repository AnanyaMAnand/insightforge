import {
  AlertCircle,
  AlertTriangle,
  BarChart3,
  ShieldAlert
} from "lucide-react";

import {
  useSearchParams
} from "react-router-dom";

import {
  useCurrentDataset
} from "../hooks/useDataset";

import {
  useAnomalies,
  useAnomaly
} from "../hooks/useAnomalies";

import AnomalyTable
  from "../components/anomalies/AnomalyTable";

import AnomalyDetail
  from "../components/anomalies/AnomalyDetail";

import LoadingState
  from "../components/common/LoadingState";

import ErrorState
  from "../components/common/ErrorState";

import EmptyState
  from "../components/common/EmptyState";

import Badge
  from "../components/common/Badge";

import type {
  Anomaly
} from "../types/anomaly";

export default function Anomalies() {

  const [
    searchParams,
    setSearchParams
  ] = useSearchParams();

  const selectedId =
    searchParams.get(
      "selected"
    ) ?? undefined;

  const datasets = useCurrentDataset();
  const dataset = datasets.dataset;

  const anomalies =
    useAnomalies(dataset?.id);

  const selectedAnomaly =
    useAnomaly(
      dataset?.id,
      selectedId
    );

  if (
    datasets.isLoading ||
    anomalies.isLoading
  ) {
    return (
      <LoadingState
        message="Scanning anomaly records..."
      />
    );
  }

  if (
    datasets.isError ||
    anomalies.isError
  ) {
    const error =
      datasets.error ??
      anomalies.error;

    return (
      <ErrorState
        message={
          error?.message ??
          "The anomaly analysis could not be loaded."
        }
        onRetry={() => {
          datasets.refetch();
          anomalies.refetch();
        }}
      />
    );
  }

  if (!dataset) {
    return (
      <EmptyState
        title="No dataset loaded"
        description="Upload a workbook and run an analysis before investigating anomalies."
      />
    );
  }

  const anomalyRows =
    anomalies.data?.anomalies ??
    [];

  const selected =
    selectedAnomaly.data ??
    anomalyRows.find(
      (item) =>
        item.id === selectedId
    );

  const selectAnomaly = (
    anomaly: Anomaly
  ) => {

    setSearchParams({
      selected: anomaly.id
    });
  };

  const clearSelection = () => {
    setSearchParams({});
  };

  const critical =
    anomalyRows.filter(
      (item) =>
        item.severity ===
        "critical"
    ).length;

  const high =
    anomalyRows.filter(
      (item) =>
        item.severity ===
        "high"
    ).length;

  const medium =
    anomalyRows.filter(
      (item) =>
        item.severity ===
        "medium"
    ).length;

  const low =
    anomalyRows.filter(
      (item) =>
        item.severity ===
        "low"
    ).length;

  return (
    <div>

      {/* Summary */}

      <section className="section">

        <div className="anomaly-summary">

          <div className="anomaly-summary__intro">

            <div className="anomaly-summary__icon">
              <ShieldAlert
                size={18}
              />
            </div>

            <div>

              <div className="anomaly-summary__title">
                {anomalyRows.length} anomalies detected
              </div>

              <div className="anomaly-summary__description">
                Ranked by severity and statistical
                confidence.
              </div>

            </div>

          </div>

          <div className="anomaly-severity-summary">

            <div className="severity-counter severity-counter--critical">
              <span>
                Critical
              </span>
              <strong>
                {critical}
              </strong>
            </div>

            <div className="severity-counter severity-counter--high">
              <span>
                High
              </span>
              <strong>
                {high}
              </strong>
            </div>

            <div className="severity-counter severity-counter--medium">
              <span>
                Medium
              </span>
              <strong>
                {medium}
              </strong>
            </div>

            <div className="severity-counter">
              <span>
                Low
              </span>
              <strong>
                {low}
              </strong>
            </div>

          </div>

        </div>

      </section>

      {/* Main table */}

      <section className="section">

        <div className="surface">

          <div className="panel-header">

            <div>
              <h2 className="section-title">
                Detected anomalies
              </h2>

              <div className="section-subtitle">
                Select an event to open the investigation
                workspace.
              </div>
            </div>

            <Badge tone="neutral">
              {anomalyRows.length} total
            </Badge>

          </div>

          {anomalyRows.length === 0 ? (
            <div className="anomaly-no-results">

              <div className="anomaly-no-results__icon">
                <BarChart3 size={18} />
              </div>

              <div>
                <strong>
                  No statistically significant anomalies
                </strong>

                <p>
                  The latest analysis did not identify
                  material deviations requiring investigation.
                </p>
              </div>

            </div>
          ) : (
            <AnomalyTable
              anomalies={anomalyRows}
              selectedId={selectedId}
              onSelect={
                selectAnomaly
              }
            />
          )}

        </div>

      </section>

      {/* Investigation */}

      {selectedId && (
        <section className="section">

          {selectedAnomaly.isLoading ? (
            <LoadingState
              message="Loading anomaly evidence..."
            />
          ) : selectedAnomaly.isError ? (
            <ErrorState
              message={
                selectedAnomaly.error.message
              }
              onRetry={() =>
                selectedAnomaly.refetch()
              }
            />
          ) : selected ? (
            <>

              <div className="investigation-toolbar">

                <div>
                  <div className="investigation-toolbar__label">
                    SELECTED EVENT
                  </div>

                  <div className="investigation-toolbar__name">
                    {selected.metric}
                    {" · "}
                    {selected.period}
                  </div>
                </div>

                <button
                  className="investigation-close"
                  onClick={
                    clearSelection
                  }
                >
                  Close investigation
                </button>

              </div>

              <AnomalyDetail
                anomaly={selected}
              />

            </>
          ) : (
            <div className="surface">
              <div className="anomaly-not-found">
                <AlertCircle
                  size={18}
                />

                <div>
                  <strong>
                    Anomaly no longer available
                  </strong>

                  <p>
                    The selected anomaly could not
                    be found in the latest analysis.
                  </p>
                </div>
              </div>
            </div>
          )}

        </section>
      )}

    </div>
  );
}