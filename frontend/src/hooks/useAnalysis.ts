import { useQuery } from "@tanstack/react-query";

import {
  getDataQuality,
  getOverview,
  getPerformance,
  getRootCauses, getAnalysisStatus, getHistory
} from "../services/analysis";

export function useOverview(
  datasetId: string | undefined
) {
  return useQuery({
    queryKey: [
      "overview",
      datasetId
    ],
    queryFn: () =>
      getOverview(datasetId!),
    enabled: Boolean(datasetId),
    refetchInterval: false
  });
}

export function usePerformance(
  datasetId: string | undefined
) {
  return useQuery({
    queryKey: [
      "performance",
      datasetId
    ],
    queryFn: () =>
      getPerformance(datasetId!),
    enabled: Boolean(datasetId)
  });
}

export function useRootCauses(
  datasetId: string | undefined, anomalyId?: string
) {
  return useQuery({
    queryKey: [
      "root-causes",
      datasetId
    ],
    queryFn: () =>
      getRootCauses(datasetId!, anomalyId!),
    enabled: Boolean(datasetId && anomalyId)
  });
}

export function useDataQuality(
  datasetId: string | undefined
) {
  return useQuery({
    queryKey: [
      "data-quality",
      datasetId
    ],
    queryFn: () =>
      getDataQuality(datasetId!),
    enabled: Boolean(datasetId)
  });
}
export function useAnalysisStatus(
  datasetId?: string
) {
  return useQuery({
    queryKey: [
      "analysis-status",
      datasetId
    ],
    queryFn: () =>
      getAnalysisStatus(
        datasetId as string
      ),
    enabled:
      Boolean(datasetId),
    refetchInterval: (
      query
    ) => {

      const status =
        query.state.data?.status;

      if (
        status === "completed" ||
        status === "failed"
      ) {
        return false;
      }

      return 1500;
    }
  });
}
export function useHistory(datasetId?: string) { return useQuery({queryKey: ["history", datasetId], queryFn: () => getHistory(datasetId!), enabled: Boolean(datasetId)}); }
