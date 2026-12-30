import { useEffect, useState } from "react";
import {
  useMutation,
  useQuery,
  useQueryClient
} from "@tanstack/react-query";

import {
  analyzeDataset,
  getDataset,
  getDatasets,
  uploadDataset
} from "../services/datasets";

const activeDatasetEvent = "insightforge:active-dataset";
const exampleDatasetNames = new Set([
  "sample_finance.json",
  "sample_retail.csv",
  "sample_sales.xlsx",
]);

export function setActiveDatasetId(datasetId: string) {
  localStorage.setItem("activeDatasetId", datasetId);
  window.dispatchEvent(new Event(activeDatasetEvent));
}

export function useDatasets() {
  return useQuery({
    queryKey: ["datasets"],
    queryFn: getDatasets
  });
}

export function useCurrentDataset() {
  const datasets = useDatasets();
  const [activeDatasetId, setActiveDatasetIdState] = useState(
    () => localStorage.getItem("activeDatasetId")
  );
  const availableDatasets = (datasets.data?.datasets ?? []).filter(
    dataset =>
      dataset.file_available !== false &&
      !exampleDatasetNames.has(dataset.filename?.toLowerCase() ?? "")
  );
  const dataset =
    availableDatasets.find(item => item.id === activeDatasetId) ??
    availableDatasets[0];

  useEffect(() => {
    const syncActiveDataset = () => {
      setActiveDatasetIdState(localStorage.getItem("activeDatasetId"));
    };
    window.addEventListener(activeDatasetEvent, syncActiveDataset);
    return () => window.removeEventListener(activeDatasetEvent, syncActiveDataset);
  }, []);

  useEffect(() => {
    if (dataset && dataset.id !== activeDatasetId) {
      setActiveDatasetId(dataset.id);
    } else if (!dataset && activeDatasetId && datasets.data) {
      localStorage.removeItem("activeDatasetId");
      setActiveDatasetIdState(null);
    }
  }, [activeDatasetId, dataset, datasets.data]);

  return { ...datasets, dataset, availableDatasets };
}

export function useDataset(
  datasetId: string | undefined
) {
  return useQuery({
    queryKey: [
      "dataset",
      datasetId
    ],
    queryFn: () =>
      getDataset(datasetId!),
    enabled: Boolean(datasetId)
  });
}

export function useUploadDataset() {

  const queryClient =
    useQueryClient();

  return useMutation({
    mutationFn: uploadDataset,

    onSuccess: () => {
      queryClient.invalidateQueries({
        queryKey: ["datasets"]
      });
    }
  });
}

export function useAnalyzeDataset() {

  const queryClient =
    useQueryClient();

  return useMutation({
    mutationFn: analyzeDataset,

    onSuccess: (
      _data,
      datasetId
    ) => {

      queryClient.invalidateQueries({
        queryKey: [
          "dataset",
          datasetId
        ]
      });

      queryClient.invalidateQueries({
        queryKey: [
          "overview",
          datasetId
        ]
      });

      queryClient.invalidateQueries({
        queryKey: [
          "anomalies",
          datasetId
        ]
      });
    }
  });
}