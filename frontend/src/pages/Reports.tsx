import {
  FileOutput
} from "lucide-react";

import {
  useState
} from "react";

import {
  useCurrentDataset
} from "../hooks/useDataset";

import ReportGenerator
  from "../components/reports/ReportGenerator";

import LoadingState
  from "../components/common/LoadingState";

import ErrorState
  from "../components/common/ErrorState";

import EmptyState
  from "../components/common/EmptyState";

import {
  createReport
} from "../services/reports";

import type {
  ReportFormat,
  ReportType
} from "../types/report";

export default function Reports() {

  const datasets = useCurrentDataset();
  const dataset = datasets.dataset;

  const [
    generating,
    setGenerating
  ] = useState(false);

  const [
    error,
    setError
  ] = useState<string | null>(
    null
  );

  if (datasets.isLoading) {
    return (
      <LoadingState
        message="Loading report workspace..."
      />
    );
  }

  if (datasets.isError) {
    return (
      <ErrorState
        message={
          datasets.error.message
        }
      />
    );
  }

  if (!dataset) {
    return (
      <EmptyState
        title="No dataset loaded"
        description="Upload and analyze a workbook before generating reports."
      />
    );
  }

  const generate = async (
    type: ReportType,
    format: ReportFormat
  ) => {

    setGenerating(true);
    setError(null);

    try {

      const result =
        await createReport(
          dataset.id,
          {
            type,
            format
          }
        );

      if (result.download_url) {
        window.location.href =
          result.download_url;
      }

    } catch (reportError) {

      setError(
        reportError instanceof Error
          ? reportError.message
          : "Report generation failed."
      );

    } finally {
      setGenerating(false);
    }
  };

  return (
    <div>

      <div className="page-introduction">

        <div className="page-introduction__icon">
          <FileOutput size={18} />
        </div>

        <div>
          <h1 className="page-title">
            Reports
          </h1>

          <p className="page-description">
            Generate evidence-based business
            reports from the latest analysis.
          </p>
        </div>

      </div>

      {error && (
        <div className="page-error">
          {error}
        </div>
      )}

      <section className="section">

        <ReportGenerator
          onGenerate={
            generate
          }
          generating={
            generating
          }
        />

      </section>

    </div>
  );
}