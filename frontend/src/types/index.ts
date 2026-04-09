export interface DatasetInfo {
  name: string
  filename: string
  description: string
  type: string
  rows: number
  columns: number
}

export interface UploadResponse {
  session_id: string
  filename: string
  rows: number
  columns: number
  column_names: string[]
  preview: Record<string, unknown>[]
}

export type StepStatus = 'pending' | 'running' | 'completed' | 'error'

export interface StepState {
  status: StepStatus
  reasoning: string
  results: StepResults | null
}

export interface StepResults {
  summary?: string
  visualizations?: Visualization[]
  insights?: Insight[]
  anomalies?: Anomaly[]
  suggestions?: FeatureSuggestion[]
  recommendations?: ModelRecommendation[]
  executive_summary?: string
  key_findings?: BusinessFinding[]
  risks_and_concerns?: Risk[]
  suggested_kpis?: KPI[]
  next_steps?: string[]
  full_report?: string
  code_snippets?: string[]
  evaluation_code?: string
  [key: string]: unknown
}

export interface Visualization {
  type: string
  title: string
  plotly_json: PlotlyJSON
}

export interface PlotlyJSON {
  data: unknown[]
  layout: Record<string, unknown>
}

export interface Insight {
  title: string
  description: string
  supporting_data?: string
  importance: 'high' | 'medium' | 'low'
  category: string
}

export interface Anomaly {
  title: string
  description: string
  severity: 'critical' | 'warning' | 'info'
  affected_rows?: number
  affected_column?: string
  recommendation: 'investigate' | 'remove' | 'correct' | 'monitor'
  details?: string
}

export interface FeatureSuggestion {
  title: string
  description: string
  python_code: string
  priority: 'high' | 'medium' | 'low'
  category: string
}

export interface ModelRecommendation {
  rank: number
  model_name: string
  model_id: string
  reasoning: string
  python_code: string
  expected_performance?: string
  caveats?: string
}

export interface BusinessFinding {
  finding: string
  business_impact: string
  recommended_action: string
  priority: 'high' | 'medium' | 'low'
}

export interface Risk {
  risk: string
  severity: 'high' | 'medium' | 'low'
  mitigation: string
}

export interface KPI {
  kpi_name: string
  description: string
  current_value?: string
  target?: string
}

export const PIPELINE_STEPS = [
  { id: 'data_profiler', label: 'Data Profiler', layer: 'eda' },
  { id: 'eda', label: 'EDA', layer: 'eda' },
  { id: 'insights', label: 'Key Insights', layer: 'eda' },
  { id: 'anomaly_detection', label: 'Anomaly Detection', layer: 'eda' },
  { id: 'feature_engineer', label: 'Feature Engineering', layer: 'copilot' },
  { id: 'model_recommender', label: 'Model Recommendations', layer: 'copilot' },
  { id: 'business_interpreter', label: 'Decision Copilot', layer: 'copilot' },
  { id: 'reporter', label: 'Final Report', layer: 'report' },
] as const

export type StepId = typeof PIPELINE_STEPS[number]['id']
