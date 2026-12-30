export type ReportType =
  | "executive"
  | "anomaly"
  | "data_quality"
  | "full";

export type ReportFormat =
  | "pdf"
  | "xlsx"
  | "csv";

export interface ReportRequest {
  type: ReportType;
  format: ReportFormat;
}

export interface ReportResponse {
  report_id: string;
  format: ReportFormat;
  status: string;
  download_url: string;
}