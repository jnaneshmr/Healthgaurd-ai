import React, { useState, useEffect } from 'react';
import { Header } from './components/Header';
import { DisclaimerModal } from './components/DisclaimerModal';
import { Overview } from './pages/Overview';
import { CardioPredictor } from './pages/CardioPredictor';
import { DiabetesPredictor } from './pages/DiabetesPredictor';
import { ModelComparison } from './pages/ModelComparison';
import { ModelCards } from './pages/ModelCards';
import { Roadmap } from './pages/Roadmap';
import { HealthStatus } from './types';
import { api } from './services/api';

export const App: React.FC = () => {
  const [activeTab, setActiveTab] = useState<string>('overview');
  const [isDisclaimerOpen, setIsDisclaimerOpen] = useState<boolean>(false);
  const [health, setHealth] = useState<HealthStatus | null>(null);

  useEffect(() => {
    api.getHealth().then(setHealth).catch(() => {});
  }, []);

  return (
    <div className="min-h-screen bg-slate-50 text-slate-900 flex flex-col font-sans">
      {/* Top Navigation */}
      <Header
        activeTab={activeTab}
        setActiveTab={setActiveTab}
        health={health}
        onOpenDisclaimer={() => setIsDisclaimerOpen(true)}
      />

      {/* Main Container */}
      <main className="flex-1 max-w-7xl w-full mx-auto px-4 sm:px-6 lg:px-8 py-8">
        {activeTab === 'overview' && <Overview onNavigate={setActiveTab} />}
        {activeTab === 'cardio' && <CardioPredictor />}
        {activeTab === 'diabetes' && <DiabetesPredictor />}
        {activeTab === 'benchmark' && <ModelComparison />}
        {activeTab === 'governance' && <ModelCards />}
        {activeTab === 'roadmap' && <Roadmap />}
      </main>

      {/* Footer */}
      <footer className="border-t border-slate-200 bg-white py-6">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 flex flex-col sm:flex-row items-center justify-between gap-4 text-xs text-slate-500">
          <p>
            <strong>HealthGuard AI</strong> — Intelligent Predictive Healthcare Analytics Using ML, DL &amp; Explainable AI.
          </p>
          <div className="flex items-center gap-4">
            <button onClick={() => setIsDisclaimerOpen(true)} className="hover:text-slate-800 underline">
              Medical Disclaimer
            </button>
            <span>•</span>
            <span>FastAPI Backend: http://127.0.0.1:8000</span>
          </div>
        </div>
      </footer>

      {/* Disclaimer Modal */}
      <DisclaimerModal
        isOpen={isDisclaimerOpen}
        onClose={() => setIsDisclaimerOpen(false)}
      />
    </div>
  );
};

export default App;
