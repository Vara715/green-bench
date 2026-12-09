export interface SystemInfo {
  os: string;
  cpu_model: string;
  cpu_cores_physical: number;
  cpu_cores_logical: number;
  total_ram_gb: number;
  available_ram_gb: number;
  python_version: string;
  python_available: boolean;
  node_version: string;
  node_available: boolean;
  go_version: string;
  go_available: boolean;
  rust_version: string;
  rust_available: boolean;
  docker_version: string;
  docker_available: boolean;
  rapl_available: boolean;
  energy_meter_status: "REAL MEASUREMENT" | "UNAVAILABLE";
  energy_status_message: string;
}

export interface DashboardData {
  total_experiments: number;
  total_runs: number;
  workloads_tested: number;
  languages_tested: number;
  average_energy_joules: number | null;
  average_execution_time_ms: number;
  data_source_filter?: string;
  source_counts?: { demo_runs: number; live_runs: number };
  energy_by_language: { language: string; energy_joules: number | null; run_count: number }[];
  execution_time_by_language: { language: string; execution_time_ms: number; run_count: number }[];
  energy_vs_time: {
    id: number;
    language: string;
    workload: string;
    execution_time_ms: number;
    energy_joules: number;
    data_source: string;
  }[];
  resource_utilization: {
    language: string;
    cpu_percent: number;
    memory_mb: number;
    throughput: number;
  }[];
  recent_experiments: {
    id: number;
    workload: string;
    language: string;
    deployment: string;
    optimization: string;
    concurrency: number;
    repetitions: number;
    status: string;
    created_at: string;
    avg_time_ms: number;
    avg_energy_joules: number | null;
    runs_count: number;
    data_source?: string | null;
  }[];
}

export interface BenchmarkRun {
  id: number;
  run_number: number;
  execution_time_ms: number;
  energy_joules: number | null;
  energy_available: boolean;
  data_source: string;
  cpu_percent: number;
  memory_mb: number;
  throughput: number;
  status: string;
  error_message: string | null;
  created_at: string;
}

export interface Experiment {
  id: number;
  workload: string;
  language: string;
  deployment: string;
  optimization: string;
  concurrency: number;
  repetitions: number;
  status: string;
  created_at: string;
  runs_count?: number;
  runs?: BenchmarkRun[];
  stage?: string | null;
  completed_runs?: number;
  error_message?: string | null;
  summary?: any;
}

export interface FlatResult {
  run_id: number;
  experiment_id: number;
  workload: string;
  language: string;
  deployment: string;
  optimization: string;
  concurrency: number;
  run_number: number;
  execution_time_ms: number;
  energy_joules: number | null;
  energy_available: boolean;
  data_source: string;
  cpu_percent: number;
  memory_mb: number;
  throughput: number;
  status: string;
  error_message: string | null;
  created_at: string;
}

export interface ComparisonItem {
  language: string;
  execution_time_ms: number;
  energy_joules: number | null;
  cpu_percent: number;
  memory_mb: number;
  throughput: number;
  energy_efficiency: number | null;
  sample_size: number;
}

export interface StatisticsData {
  sample_count: number;
  overall_energy: {
    mean: number;
    min: number;
    max: number;
    std_dev: number;
  };
  correlations: {
    energy_vs_execution_time: number;
    energy_vs_cpu_utilization: number;
    energy_vs_memory_usage: number;
    energy_vs_throughput: number;
  };
  efficiency_by_language: {
    language: string;
    average_energy_joules: number;
    average_throughput: number;
    average_time_ms: number;
    energy_efficiency: number;
    sample_count: number;
  }[];
  energy_vs_execution_time: { id: number; language: string; workload: string; x: number; y: number }[];
  cpu_vs_energy: { id: number; language: string; workload: string; x: number; y: number }[];
  memory_vs_energy: { id: number; language: string; workload: string; x: number; y: number }[];
  throughput_vs_energy: { id: number; language: string; workload: string; x: number; y: number }[];
  research_disclaimer: string;
  efficiency_note?: string | null;
  workload?: string | null;
  data_source?: string;
  correlation_details?: Record<string, { r: number | null; p_value: number | null; n: number }>;
}

export interface PredictionResult {
  predicted_energy_joules: number | null;
  confidence_interval_low: number | null;
  confidence_interval_high: number | null;
  r2_score: number | null;
  mae: number | null;
  rmse: number | null;
  samples_count: number;
  disclaimer: string;
  status?: string;
  data_source?: string | null;
  is_prototype?: boolean;
  clamped_to_zero?: boolean;
}
