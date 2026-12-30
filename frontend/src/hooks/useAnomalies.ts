import {
  useQuery
} from "@tanstack/react-query";

import {
  getAnomalies,
  getAnomaly
} from "../services/analysis";

export function useAnomalies(
  datasetId: string | undefined
) {
  return useQuery({
    queryKey: [
      "anomalies",
      datasetId
    ],
    queryFn: () =>
      getAnomalies(datasetId!),
    enabled: Boolean(datasetId)
  });
}

export function useAnomaly(
  datasetId: string | undefined,
  anomalyId: string | undefined
) {
  return useQuery({
    queryKey: [
      "anomaly",
      datasetId,
      anomalyId
    ],
    queryFn: () =>
      getAnomaly(
        datasetId!,
        anomalyId!
      ),
    enabled:
      Boolean(datasetId) &&
      Boolean(anomalyId)
  });
}