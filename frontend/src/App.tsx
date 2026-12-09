import React, { useState, useEffect } from 'react';
import { Sidebar } from './components/Sidebar';
import { Header } from './components/Header';
import { SystemInfoModal } from './components/SystemInfoModal';
import { DashboardPage } from './pages/DashboardPage';
import { RunExperimentPage } from './pages/RunExperimentPage';
import { BenchmarksPage } from './pages/BenchmarksPage';
import { ResultsPage } from './pages/ResultsPage';
import { ComparePage } from './pages/ComparePage';
import { EnergyAnalysisPage } from './pages/EnergyAnalysisPage';
import { PredictionPage } from './pages/PredictionPage';
import { DatasetPage } from './pages/DatasetPage';
import { api } from './services/api';
import type { DataSourceView } from './services/api';
import type { DashboardData, SystemInfo } from './types';

export const App: React.FC = () => {
  const [currentTab, setCurrentTab] = useState('dashboard');
  const [dashboardData, setDashboardData] = useState<DashboardData | null>(null);
  const [systemInfo, setSystemInfo] = useState<SystemInfo | null>(null);
  const [loadingDashboard, setLoadingDashboard] = useState(true);
  const [isRefreshing, setIsRefreshing] = useState(false);
  const [isSystemInfoOpen, setIsSystemInfoOpen] = useState(false);
  const [source, setSourceState] = useState<DataSourceView>('DEMO DATA');

  const changeSource = (s: DataSourceView) => {
    api.setSource(s);
    setSourceState(s);
  };

  const fetchGlobalData = async (chosen: DataSourceView = source) => {
    api.setSource(chosen);
    try {
      const [dash, sys] = await Promise.all([
        api.getDashboard(),
        api.getSystemInfo()
      ]);
      setDashboardData(dash);
      setSystemInfo(sys);
    } catch (err) {
      console.error('Error fetching global telemetry:', err);
    } finally {
      setLoadingDashboard(false);
      setIsRefreshing(false);
    }
  };

  useEffect(() => {
    fetchGlobalData(source);
  }, [source]);

  const handleRefresh = () => {
    setIsRefreshing(true);
    fetchGlobalData();
  };

  // After the user ran real benchmarks, show them (not the seeded demo values)
  const showLive = (tab: string) => {
    changeSource('LIVE');
    setCurrentTab(tab);
  };

  const getPageInfo = () => {
    switch (currentTab) {
      case 'dashboard':
        return {
          title: 'GreenBench Dashboard',
          subtitle: 'Empirical software energy analysis & performance telemetry'
        };
      case 'run':
        return {
          title: 'Run Experiment',
          subtitle: 'Configure deterministic workloads and execute live benchmarks'
        };
      case 'benchmarks':
        return {
          title: 'Workload Specifications',
          subtitle: 'Algorithmic properties, deterministic parameters & source details'
        };
      case 'results':
        return {
          title: 'Benchmark Results',
          subtitle: 'Detailed tabular records with filtering, searching, and sorting'
        };
      case 'compare':
        return {
          title: 'Multi-Language Comparison',
          subtitle: 'Side-by-side empirical performance and energy efficiency charts'
        };
      case 'analysis':
        return {
          title: 'Energy Analysis',
          subtitle: 'Statistical distributions, efficiency metrics & Pearson correlations'
        };
      case 'prediction':
        return {
          title: 'Machine Learning Prediction',
          subtitle: 'Scikit-learn baseline linear model for energy estimation'
        };
      case 'dataset':
        return {
          title: 'Benchmark Dataset',
          subtitle: 'Corpus of observations with direct CSV and JSON export'
        };
      default:
        return { title: 'GreenBench', subtitle: 'Software Energy Framework' };
    }
  };

  const pageInfo = getPageInfo();

  return (
    <div className="flex h-screen bg-[#0b0f19] text-slate-100 overflow-hidden font-sans">
      {/* Sidebar Navigation */}
      <Sidebar
        currentTab={currentTab}
        setCurrentTab={setCurrentTab}
        onOpenSystemInfo={() => setIsSystemInfoOpen(true)}
      />

      {/* Main Content Area */}
      <div className="flex-1 flex flex-col min-w-0 overflow-hidden">
        <Header
          title={pageInfo.title}
          subtitle={pageInfo.subtitle}
          systemInfo={systemInfo}
          onRunNewClick={currentTab !== 'run' ? () => setCurrentTab('run') : undefined}
          onRefresh={handleRefresh}
          isRefreshing={isRefreshing}
          source={source}
          onSourceChange={changeSource}
        />

        {/* Data provenance banner: always visible */}
        <div
          className={`px-8 py-1.5 text-[11px] border-b flex items-center gap-2 shrink-0 ${
            source === 'DEMO DATA'
              ? 'bg-sky-950/60 border-sky-900 text-sky-200'
              : source === 'LIVE'
              ? 'bg-emerald-950/50 border-emerald-900 text-emerald-200'
              : 'bg-amber-950/50 border-amber-900 text-amber-200'
          }`}
        >
          {source === 'DEMO DATA' && (
            <span><strong>DEMO DATA</strong> — synthetic, seeded values for demonstration. They are not hardware measurements and support no research conclusions.</span>
          )}
          {source === 'LIVE' && (
            <span>
              <strong>LIVE</strong> — benchmarks executed on this machine.{' '}
              {systemInfo?.rapl_available
                ? 'Energy: REAL MEASUREMENT (Intel RAPL).'
                : 'Energy: UNAVAILABLE — Hardware energy measurement unavailable on this system.'}
            </span>
          )}
          {source === 'ALL' && (
            <span><strong>MIXED VIEW</strong> — demo and live values are combined. Do not draw conclusions from this view.</span>
          )}
        </div>

        <main key={source} className="flex-1 overflow-y-auto p-8">
          {currentTab === 'dashboard' && (
            <DashboardPage
              data={dashboardData}
              loading={loadingDashboard}
              onNavigateToRun={() => setCurrentTab('run')}
              onNavigateToResults={() => setCurrentTab('results')}
            />
          )}

          {currentTab === 'run' && (
            <RunExperimentPage
              onNavigateToResults={() => showLive('results')}
              onNavigateToCompare={() => showLive('compare')}
            />
          )}

          {currentTab === 'benchmarks' && <BenchmarksPage />}

          {currentTab === 'results' && <ResultsPage />}

          {currentTab === 'compare' && <ComparePage />}

          {currentTab === 'analysis' && <EnergyAnalysisPage />}

          {currentTab === 'prediction' && <PredictionPage />}

          {currentTab === 'dataset' && <DatasetPage />}
        </main>
      </div>

      {/* System Information Modal */}
      <SystemInfoModal
        isOpen={isSystemInfoOpen}
        onClose={() => setIsSystemInfoOpen(false)}
        info={systemInfo}
      />
    </div>
  );
};

export default App;
