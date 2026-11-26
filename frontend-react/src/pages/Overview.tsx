import React from 'react';
import { Heart, Activity, ShieldCheck, Database, Award, ArrowRight, Zap, CheckCircle2 } from 'lucide-react';

interface OverviewProps {
  onNavigate: (tab: string) => void;
}

export const Overview: React.FC<OverviewProps> = ({ onNavigate }) => {
  return (
    <div className="space-y-8 animate-fade-in">
      {/* Hero Banner */}
      <div className="relative overflow-hidden rounded-3xl bg-gradient-to-br from-slate-900 via-slate-800 to-sky-950 text-white p-8 sm:p-10 shadow-xl">
        <div className="relative z-10 max-w-3xl">
          <div className="inline-flex items-center gap-2 px-3 py-1 rounded-full bg-sky-500/20 border border-sky-400/30 text-sky-300 text-xs font-semibold mb-4">
            <ShieldCheck className="w-3.5 h-3.5" />
            <span>Honest Machine Learning & Explainable AI (XAI)</span>
          </div>
          <h1 className="text-3xl sm:text-4xl font-extrabold tracking-tight leading-tight">
            Predictive Healthcare Intelligence with Clinical Transparency
          </h1>
          <p className="mt-3 text-slate-300 text-sm sm:text-base leading-relaxed">
            HealthGuard AI combines leak-free predictive modeling, honest probability calibration (Brier scores), demographic fairness audits, and decomposed feature attributions to support clinical risk stratification.
          </p>
          <div className="mt-6 flex flex-wrap gap-3">
            <button
              onClick={() => onNavigate('cardio')}
              className="flex items-center gap-2 px-5 py-2.5 rounded-xl bg-sky-500 hover:bg-sky-400 text-white text-xs font-bold shadow-lg shadow-sky-500/30 transition-all hover:translate-y-[-1px]"
            >
              <Heart className="w-4 h-4" />
              <span>Evaluate Cardiovascular Risk</span>
            </button>
            <button
              onClick={() => onNavigate('diabetes')}
              className="flex items-center gap-2 px-5 py-2.5 rounded-xl bg-white/10 hover:bg-white/20 text-white border border-white/20 text-xs font-bold transition-all"
            >
              <Activity className="w-4 h-4" />
              <span>Screen Type-2 Diabetes Risk</span>
            </button>
          </div>
        </div>

        {/* Subtle background glow */}
        <div className="absolute right-0 top-0 -mt-12 -mr-12 w-96 h-96 rounded-full bg-sky-500/15 blur-3xl pointer-events-none"></div>
      </div>

      {/* Metrics Highlights */}
      <div className="grid grid-cols-2 sm:grid-cols-4 gap-4">
        {[
          { label: 'Cardio CV AUROC', value: '0.8809', sub: 'Calibrated LogReg (UCI Heart)', icon: Award },
          { label: 'Diabetes CV AUROC', value: '0.8229', sub: 'PyTorch MLP (50k CDC)', icon: Zap },
          { label: 'Audit Guarantee', value: '0.000', sub: 'Verified Zero Target Leakage', icon: ShieldCheck },
          { label: 'Dual-Audit XAI', value: '80%', sub: 'SHAP / LIME Rank Consensus', icon: CheckCircle2 }
        ].map((stat, idx) => (
          <div key={idx} className="bg-white p-5 rounded-2xl border border-slate-200/80 shadow-sm flex flex-col justify-between">
            <div className="flex items-center justify-between text-slate-400 mb-2">
              <span className="text-xs font-semibold uppercase tracking-wider">{stat.label}</span>
              <stat.icon className="w-4 h-4 text-sky-600" />
            </div>
            <div>
              <span className="text-2xl font-extrabold text-slate-900 tracking-tight">{stat.value}</span>
              <p className="text-[11px] text-slate-500 mt-0.5">{stat.sub}</p>
            </div>
          </div>
        ))}
      </div>

      {/* Interactive Clinical Launchers */}
      <div className="grid md:grid-cols-2 gap-6">
        {/* Cardio Card */}
        <div
          onClick={() => onNavigate('cardio')}
          className="group cursor-pointer bg-white rounded-3xl p-7 border border-slate-200/80 hover:border-sky-300 hover:shadow-xl transition-all duration-200 relative overflow-hidden"
        >
          <div className="w-12 h-12 rounded-2xl bg-rose-50 text-rose-600 flex items-center justify-center mb-5 group-hover:scale-110 transition-transform">
            <Heart className="w-6 h-6" />
          </div>
          <span className="inline-block px-2.5 py-0.5 rounded text-[10px] font-bold bg-emerald-100 text-emerald-800 uppercase tracking-wider mb-2">
            Module 1 • Implemented & Active
          </span>
          <h3 className="text-lg font-bold text-slate-900 group-hover:text-sky-600 transition-colors">
            Cardiovascular Disease Risk Stratification
          </h3>
          <p className="text-xs text-slate-500 mt-2 leading-relaxed">
            Evaluates hemodynamics, exercise ECG stress testing, fluoroscopy vessel staining, and ST slope to predict coronary artery disease.
          </p>
          <div className="mt-5 flex items-center gap-2 text-xs font-bold text-sky-600 group-hover:gap-3 transition-all">
            <span>Launch Clinical Predictor</span>
            <ArrowRight className="w-4 h-4" />
          </div>
        </div>

        {/* Diabetes Card */}
        <div
          onClick={() => onNavigate('diabetes')}
          className="group cursor-pointer bg-white rounded-3xl p-7 border border-slate-200/80 hover:border-sky-300 hover:shadow-xl transition-all duration-200 relative overflow-hidden"
        >
          <div className="w-12 h-12 rounded-2xl bg-sky-50 text-sky-600 flex items-center justify-center mb-5 group-hover:scale-110 transition-transform">
            <Activity className="w-6 h-6" />
          </div>
          <span className="inline-block px-2.5 py-0.5 rounded text-[10px] font-bold bg-emerald-100 text-emerald-800 uppercase tracking-wider mb-2">
            Module 2 • Implemented & Active
          </span>
          <h3 className="text-lg font-bold text-slate-900 group-hover:text-sky-600 transition-colors">
            Type-2 Diabetes Metabolic Risk Screening
          </h3>
          <p className="text-xs text-slate-500 mt-2 leading-relaxed">
            Population-level epidemiological screening across 21 CDC variables combining biometric markers with social determinants of health.
          </p>
          <div className="mt-5 flex items-center gap-2 text-xs font-bold text-sky-600 group-hover:gap-3 transition-all">
            <span>Launch Population Screener</span>
            <ArrowRight className="w-4 h-4" />
          </div>
        </div>
      </div>

      {/* System Pipeline Flowchart */}
      <div className="bg-white rounded-3xl p-7 border border-slate-200/80 shadow-sm">
        <h3 className="text-sm font-bold text-slate-900 mb-4 flex items-center gap-2">
          <Database className="w-4 h-4 text-sky-600" />
          <span>Clinical Decision Pipeline Architecture</span>
        </h3>
        <div className="grid grid-cols-1 sm:grid-cols-4 gap-4 text-xs">
          <div className="p-4 rounded-2xl bg-slate-50 border border-slate-200/70">
            <span className="font-bold text-slate-800 block mb-1">1. Leak-Free Preprocessing</span>
            <p className="text-slate-500 text-[11px]">80/20 Stratified Partitioning; Implausible zeros replaced; Preprocessors fit on train folds only.</p>
          </div>
          <div className="p-4 rounded-2xl bg-slate-50 border border-slate-200/70">
            <span className="font-bold text-slate-800 block mb-1">2. Benchmarked Inference</span>
            <p className="text-slate-500 text-[11px]">Best architecture selected strictly via Stratified 5-Fold CV (LogReg for Cardio, PyTorch for Diabetes).</p>
          </div>
          <div className="p-4 rounded-2xl bg-slate-50 border border-slate-200/70">
            <span className="font-bold text-slate-800 block mb-1">3. Dual XAI Audit</span>
            <p className="text-slate-500 text-[11px]">Exact decomposed log-odds ($w_i \cdot z_i$) verified against LIME local surrogate consensus.</p>
          </div>
          <div className="p-4 rounded-2xl bg-slate-50 border border-slate-200/70">
            <span className="font-bold text-slate-800 block mb-1">4. Governance & Logging</span>
            <p className="text-slate-500 text-[11px]">Demographic fairness checked across age/sex; audit logs persisted to SQLite (`prediction_log.db`).</p>
          </div>
        </div>
      </div>
    </div>
  );
};
