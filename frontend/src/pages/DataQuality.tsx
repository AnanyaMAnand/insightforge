import {
  Database
} from "lucide-react";

import {
  useCurrentDataset
} from "../hooks/useDataset";

import {
  useDataQuality
} from "../hooks/useAnalysis";

import QualityOverview
  from "../components/data-quality/QualityOverview";

import CleaningReport
  from "../components/data-quality/CleaningReport";

import LoadingState
  from "../components/common/LoadingState";

import ErrorState
  from "../components/common/ErrorState";

import EmptyState
  from "../components/common/EmptyState";

export default function DataQuality() {

  const datasets = useCurrentDataset();
  const dataset = datasets.dataset;

  const quality =
    useDataQuality(
      dataset?.id
    );

  if (
    datasets.isLoading ||
    quality.isLoading
  ) {
    return (
      <LoadingState
        message="Inspecting workbook quality..."
      />
    );
  }

  if (
    datasets.isError ||
    quality.isError
  ) {
    const error =
      datasets.error ??
      quality.error;

    return (
      <ErrorState
        message={
          error?.message ??
          "Data quality information could not be loaded."
        }
      />
    );
  }

  if (!dataset) {
    return (
      <EmptyState
        title="No dataset loaded"
        description="Upload an Excel workbook to inspect its quality."
      />
    );
  }

  if (!quality.data) {
    return (
      <EmptyState
        title="Quality report unavailable"
        description="Run an analysis before opening the data quality report."
      />
    );
  }

  return (
    <div>

      <div className="page-introduction">

        <div className="page-introduction__icon">
          <Database size={18} />
        </div>

        <div>
          <h1 className="page-title">
            Data Quality
          </h1>

          <p className="page-description">
            Inspect workbook integrity, missing
            values, duplicates, type issues and
            automated cleaning operations.
          </p>
        </div>

      </div>

      <section className="section">

        <QualityOverview
          quality={
            quality.data
          }
        />

      </section>

      <section className="section">

        <div className="surface">

          <div className="panel-header">

            <div>
              <h2 className="section-title">
                Cleaning operations
              </h2>

              <div className="section-subtitle">
                Transformations applied before
                analytics.
              </div>
            </div>

          </div>

          <CleaningReport
            operations={quality.data?.cleaning_operations}
            cleaning_log={quality.data?.cleaning_log}
          />


        </div>

      </section>

    </div>
  );
}