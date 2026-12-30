export type DatasetStatus =
  | "uploaded"
  | "processing"
  | "completed"
  | "failed";

export interface Dataset {
  id: string;
  name: string;
  filename?: string;
  original_filename: string;
  file_size: number;
  row_count: number | null;
  column_count: number | null;
  status: DatasetStatus;
  created_at: string;
  updated_at: string;
  file_available?: boolean;
}

export interface DatasetListResponse {
  datasets: Dataset[];
  total: number;
}

export interface UploadResponse {
  dataset: Dataset;
  message: string;
}

export interface DataQualityResponse { row_count: number; column_count: number; quality_score: number; missing_values: number; duplicate_rows: number; invalid_dates: number; type_issues: number; cleaning_operations?: Array<{operation?: string; name?: string; affected_rows?: number; description?: string}>; cleaning_log?: Array<{step?: string; action?: string; details?: string; impact?: string; name?: string; description?: string}>; }

