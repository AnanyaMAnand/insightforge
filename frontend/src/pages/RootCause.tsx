import {
  GitBranch
} from "lucide-react";

import {
  useSearchParams
} from "react-router-dom";

import {
  useCurrentDataset
} from "../hooks/useDataset";

import {
  useRootCauses
} from "../hooks/useAnalysis";

import RootCauseExplorer
  from "../components/root-cause/RootCauseExplorer";

import LoadingState
  from "../components/common/LoadingState";

import ErrorState
  from "../components/common/ErrorState";

import EmptyState
  from "../components/common/EmptyState";

export default function RootCause() {

  const [
    searchParams,
    setSearchParams
  ] = useSearchParams();

  const anomalyId =
    searchParams.get(
      "anomaly"
    ) ?? undefined;

  const datasets = useCurrentDataset();
  const dataset = datasets.dataset;

  const rootCauses =
    useRootCauses(
      dataset?.id,
      anomalyId
    );

  const selectedPath =
    searchParams.getAll(
      "path"
    );

  if (
    datasets.isLoading ||
    rootCauses.isLoading
  ) {
    return (
      <LoadingState
        message="Investigating dimensional contributors..."
      />
    );
  }

  if (
    datasets.isError ||
    rootCauses.isError
  ) {
    const error =
      datasets.error ??
      rootCauses.error;

    return (
      <ErrorState
        message={
          error?.message ??
          "Root-cause analysis could not be loaded."
        }
      />
    );
  }

  if (!dataset) {
    return (
      <EmptyState
        title="No dataset loaded"
        description="Upload and analyze a workbook before investigating root causes."
      />
    );
  }

  if (!rootCauses.data) {
    return (
      <EmptyState
        title="No root-cause analysis"
        description="Select an anomaly from the Anomaly Center to investigate its dimensional contributors."
      />
    );
  }

  const selectDimension = (
    dimension: string
  ) => {

    const next =
      new URLSearchParams(
        searchParams
      );

    next.delete("path");

    [
      ...selectedPath,
      dimension
    ].forEach((item) =>
      next.append(
        "path",
        item
      )
    );

    setSearchParams(next);
  };

  const reset =
    () => {
      const next =
        new URLSearchParams(
          searchParams
        );

      next.delete("path");

      setSearchParams(next);
    };

  return (
    <div>

      <div className="page-introduction">

        <div className="page-introduction__icon">
          <GitBranch size={18} />
        </div>

        <div>
          <h1 className="page-title">
            Root Cause
          </h1>

          <p className="page-description">
            Trace anomalous business movement
            through dimensions and identify the
            strongest calculated contributors.
          </p>
        </div>

      </div>

      <RootCauseExplorer
        analysis={
          rootCauses.data
        }
        selectedPath={
          selectedPath
        }
        onSelectDimension={
          selectDimension
        }
        onReset={reset}
      />

    </div>
  );
}