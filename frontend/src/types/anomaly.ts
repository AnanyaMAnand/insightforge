export type Severity =
  | "low"
  | "medium"
  | "high"
  | "critical";

export type MemoryStatus =
  | "new"
  | "recurring"
  | "similar"
  | "escalating"
  | "resolved";

export interface Anomaly {
  id: string;
  metric: string;
  period: string;

  actual_value: number;
  expected_value: number;

  deviation: number;
  deviation_percent: number;

  severity: Severity;
  confidence: number;

  status: string;

  detection_methods: string[];

  business_impact: number;

  memory_status: MemoryStatus;

  fingerprint: {
    metric: string;
    period: string;
    direction: string;
    severity: string;

    dimensions: Array<{
      name: string;
      value: string;
    }>;

    memory_similarity?: number;

    historical_matches?: Array<{
      anomaly_id: string;
      similarity: number;
      period: string;
      severity: string;
    }>;
  };

  contributors: Array<{
    dimension: string;
    dimension_value: string;
    contribution: number;
    current_value: number;
    baseline_value: number;
    change_percent: number;
    rank: number;
  }>;

  root_cause_explanation?: string;
}

export interface AnomalyListResponse {
  anomalies: Anomaly[];
  total: number;
}

export interface AnomalyHistoryItem {
  id: string;
  metric: string;
  period: string;
  severity: Severity;
  memory_status: MemoryStatus;
  deviation_percent: number;
  business_impact: number;
}

export interface HistoryEntry {
  analysis_id: string;
  completed_at: string | null;
  anomaly_count: number;
  anomalies: AnomalyHistoryItem[];
}