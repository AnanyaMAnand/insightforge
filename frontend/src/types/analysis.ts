export interface MetricSummary {
  current: number;
  minimum: number;
  maximum: number;
  mean: number;
  change_percent: number | null;
}

export interface TimeseriesPoint {
  period: string;
  value: number;
}

export interface PerformanceMetric {
  summary: MetricSummary;
  timeseries: TimeseriesPoint[];
}

export interface PerformanceResponse {
  date_column: string | null;
  available: boolean;
  reason?: string;
  metrics: Record<string, PerformanceMetric>;
}

export interface Contributor {
  dimension: string;
  dimension_value: string;
  contribution: number;
  current_value: number;
  baseline_value: number;
  change_percent: number;
  rank: number;
}

export interface UpDownRow {
  dimension: string;
  value: string;
  metric: string;
  current: number;
  previous: number;
  change_percent: number;
  status: "up" | "down" | "flat";
}

export interface OverviewResponse {
  dataset: {
    id: string;
    name: string;
  };
  health: {
    score: number;
    label: string;
  };
  kpis: Array<{
    metric: string;
    current: number;
    previous: number | null;
    change_percent: number | null;
  }>;
  performance: PerformanceResponse;
  anomalies: {
    total: number;
    critical: number;
    high: number;
    medium: number;
    low: number;
  };
  up_down_matrix: UpDownRow[];
  summary: string | null;
  recommendations: Array<{
    text: string;
    priority: string;
  }>;
}

export interface DataQualityResponse {
  row_count: number;
  column_count: number;
  quality_score: number;
  missing_values: number;
  duplicate_rows: number;
  invalid_dates: number;
  type_issues: number;
  cleaning_operations?: Array<{
    operation?: string;
    affected_rows?: number;
    description?: string;
  }>;
  cleaning_log?: Array<{
    step?: string;
    action?: string;
    details?: string;
    impact?: string;
    name?: string;
    description?: string;
  }>;
}

export interface RootCauseContribution {
  dimension: string;
  dimension_value: string;
  contribution: number;
  current_value: number;
  baseline_value: number;
}

export interface RootCauseAnalysis {
  metric: string;
  period: string;
  deviation_percent: number;
  contributors: RootCauseContribution[];
  dimensions: Array<{
    dimension: string;
    description: string;
    values: RootCauseContribution[];
  }>;
  evidence: Array<{
    label: string;
    description: string;
  }>;
}
