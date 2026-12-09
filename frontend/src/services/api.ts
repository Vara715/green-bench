import axios from 'axios';
import type {
  SystemInfo,
  DashboardData,
  Experiment,
  FlatResult,
  ComparisonItem,
  StatisticsData,
  PredictionResult
} from '../types';

const API_BASE = import.meta.env.VITE_API_URL || 'http://127.0.0.1:8000';

const client = axios.create({
  baseURL: API_BASE,
  timeout: 120000,
});

// Global data-source view (LIVE = real runs on this machine, DEMO DATA = seeded, ALL = mixed).
// Applied automatically to the endpoints that aggregate data so demo and live values are never blended silently.
export type DataSourceView = 'LIVE' | 'DEMO DATA' | 'ALL';
let currentSource: DataSourceView = 'DEMO DATA';
const SOURCE_AWARE = ['/api/dashboard', '/api/results/compare', '/api/statistics', '/api/predictions/train', '/api/predictions/predict'];
client.interceptors.request.use((config) => {
  if (config.url && SOURCE_AWARE.includes(config.url)) {
    config.params = { ...(config.params || {}), data_source: currentSource };
  }
  return config;
});

export const api = {
  setSource(source: DataSourceView) {
    currentSource = source;
  },

  // System & Health
  async getHealth() {
    const res = await client.get('/api/health');
    return res.data;
  },

  async getSystemInfo(): Promise<SystemInfo> {
    const res = await client.get('/api/system-info');
    return res.data;
  },

  // Dashboard
  async getDashboard(): Promise<DashboardData> {
    const res = await client.get('/api/dashboard');
    return res.data;
  },

  // Experiments
  async createExperiments(payload: {
    workload: string;
    languages: string[];
    deployment: string;
    optimization: string;
    concurrency: number;
    repetitions: number;
  }): Promise<Experiment[]> {
    const res = await client.post('/api/experiments', payload);
    return res.data;
  },

  async getExperiments(): Promise<Experiment[]> {
    const res = await client.get('/api/experiments');
    return res.data;
  },

  async getExperiment(id: number): Promise<Experiment> {
    const res = await client.get(`/api/experiments/${id}`);
    return res.data;
  },

  async runExperiment(id: number): Promise<any> {
    const res = await client.post(`/api/experiments/${id}/run`);
    return res.data;
  },

  // Results
  async getResults(params: Record<string, any>): Promise<{
    total: number;
    limit: number;
    offset: number;
    items: FlatResult[];
  }> {
    const res = await client.get('/api/results', { params });
    return res.data;
  },

  async compareLanguages(params: {
    workload?: string;
    languages?: string[];
    deployment?: string;
    optimization?: string;
    concurrency?: number;
  }): Promise<{
    workload: string;
    deployment: string;
    optimization: string;
    concurrency: number;
    comparison: ComparisonItem[];
  }> {
    const res = await client.get('/api/results/compare', {
      params,
      paramsSerializer: {
        indexes: null // allows repeated params like languages=Python&languages=Go
      }
    });
    return res.data;
  },

  // Statistics
  async getStatistics(workload?: string): Promise<StatisticsData> {
    const res = await client.get('/api/statistics', { params: workload ? { workload } : {} });
    return res.data;
  },

  // Predictions
  async trainModel(): Promise<any> {
    const res = await client.post('/api/predictions/train');
    return res.data;
  },

  async predictEnergy(payload: {
    workload: string;
    language: string;
    deployment: string;
    optimization: string;
    concurrency: number;
    execution_time_ms: number;
    cpu_percent: number;
    memory_mb: number;
    throughput: number;
  }): Promise<PredictionResult> {
    const res = await client.post('/api/predictions/predict', payload);
    return res.data;
  },

  // Dataset
  async getDataset(params: Record<string, any>): Promise<{
    total: number;
    limit: number;
    offset: number;
    items: any[];
  }> {
    const res = await client.get('/api/dataset', { params });
    return res.data;
  },

  getExportCsvUrl(): string {
    return `${API_BASE}/api/dataset/export/csv`;
  },

  getExportJsonUrl(): string {
    return `${API_BASE}/api/dataset/export/json`;
  }
};
