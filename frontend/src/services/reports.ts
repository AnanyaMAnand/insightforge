import api from "./api";

import type {
  ReportRequest,
  ReportResponse
} from "../types/report";

export async function createReport(
  datasetId: string,
  request: ReportRequest
): Promise<ReportResponse> {

  const response =
    await api.post<ReportResponse>(
      `/api/v1/datasets/${datasetId}/reports`,
      request
    );

  return response.data;
}
