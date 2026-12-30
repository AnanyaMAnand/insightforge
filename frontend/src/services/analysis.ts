import api from "./api";

import type {
  OverviewResponse,
  PerformanceResponse,
  DataQualityResponse
} from "../types/analysis";

import type {
  Anomaly,
  AnomalyListResponse,
  HistoryEntry
} from "../types/anomaly";

export async function getOverview(
  datasetId: string
): Promise<OverviewResponse> {
  const response = await api.get<OverviewResponse>(
    `/api/v1/datasets/${datasetId}/overview`
  );
  return response.data;
}

export async function getPerformance(
  datasetId: string
): Promise<PerformanceResponse> {
  const response = await api.get<PerformanceResponse>(
    `/api/v1/datasets/${datasetId}/performance`
  );
  return response.data;
}

export async function getAnomalies(
  datasetId: string
): Promise<AnomalyListResponse> {
  const response = await api.get<AnomalyListResponse>(
    `/api/v1/datasets/${datasetId}/anomalies`
  );
  return response.data;
}

export async function getAnomaly(
  datasetId: string,
  anomalyId: string
): Promise<Anomaly> {
  const response = await api.get<Anomaly>(
    `/api/v1/datasets/${datasetId}/anomalies/${anomalyId}`
  );
  return response.data;
}

export async function getRootCauses(
  datasetId: string,
  anomalyId: string
) {
  const response = await api.get(
    `/api/v1/datasets/${datasetId}/root-causes?anomaly_id=${anomalyId}`
  );
  return response.data;
}

export async function getDataQuality(
  datasetId: string
): Promise<DataQualityResponse> {
  const response = await api.get<DataQualityResponse>(
    `/api/v1/datasets/${datasetId}/data-quality`
  );
  return response.data;
}

export async function getHistory(
  datasetId: string
): Promise<{
  dataset_id: string;
  history: HistoryEntry[];
}> {
  const response = await api.get(
    `/api/v1/datasets/${datasetId}/history`
  );
  return response.data;
}

export async function startAnalysis(
  datasetId: string
) {
  const response = await api.post(
    `/api/v1/datasets/${datasetId}/analyze`
  );
  return response.data;
}

export async function getAnalysisStatus(
  datasetId: string
) {
  const response = await api.get(
    `/api/v1/datasets/${datasetId}/status`
  );
  return response.data;
}

export async function queryAnalystChat(
  datasetId: string,
  query: string
) {
  const response = await api.post(
    `/api/v1/datasets/${datasetId}/chat`,
    { query }
  );
  return response.data;
}

export async function getExplorerData(
  datasetId: string,
  mode: string = "cleaned",
  page: number = 1,
  limit: number = 50,
  search: string = ""
): Promise<ExplorerDataResponse> {
  const response = await api.get<ExplorerDataResponse>(
    `/api/v1/datasets/${datasetId}/data`,
    {
      params: { mode, page, limit, search }
    }
  );
  return response.data;
}

export interface ExplorerDataColumn {
  name: string;
  dtype: string;
  missing_count: number;
  distinct_count: number;
}

export interface ExplorerDataResponse {
  dataset_id: string;
  mode: string;
  page: number;
  limit: number;
  total_rows: number;
  total_pages: number;
  columns: ExplorerDataColumn[];
  rows: Array<Record<string, unknown>>;
}
