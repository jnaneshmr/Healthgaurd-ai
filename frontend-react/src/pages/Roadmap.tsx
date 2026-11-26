import React from 'react';
import { CheckCircle2, Clock, Calendar, Sparkles } from 'lucide-react';

export const Roadmap: React.FC = () => {
  return (
    <div className="space-y-8 animate-fade-in">
      <div>
        <h2 className="text-2xl sm:text-3xl font-extrabold text-slate-900 tracking-tight">
          🗺️ Project Development Roadmap
        </h2>
        <p className="text-xs sm:text-sm text-slate-500 mt-1 max-w-3xl">
          Long-term architectural evolution and clinical validation trajectory. In accordance with clinical research ethics, all planned modules are explicitly labeled and never faked with synthetic placeholders.
        </p>
      </div>

      <div className="grid md:grid-cols-2 gap-6">
        {/* Module 1: Cardio */}
        <div className="bg-white rounded-3xl p-6 border-2 border-emerald-400 shadow-sm space-y-3">
          <div className="flex items-center justify-between">
            <span className="font-bold text-sm text-slate-900">🫀 Module 1: Cardiovascular Disease Risk</span>
            <span className="px-2.5 py-1 bg-emerald-100 text-emerald-800 rounded-full text-[10px] font-extrabold uppercase tracking-wider flex items-center gap-1">
              <CheckCircle2 className="w-3 h-3 text-emerald-600" />
              <span>Implemented & Active</span>
            </span>
          </div>
          <p className="text-xs text-slate-500 leading-relaxed">
            Coronary artery disease risk stratification from clinical hemodynamics and stress test markers. Calibrated L2 Logistic Regression, dual XAI attributions ($w_i \cdot z_i$ + LIME), and external site evaluation.
          </p>
        </div>

        {/* Module 2: Diabetes */}
        <div className="bg-white rounded-3xl p-6 border-2 border-emerald-400 shadow-sm space-y-3">
          <div className="flex items-center justify-between">
            <span className="font-bold text-sm text-slate-900">🩸 Module 2: Type-2 Diabetes Risk</span>
            <span className="px-2.5 py-1 bg-emerald-100 text-emerald-800 rounded-full text-[10px] font-extrabold uppercase tracking-wider flex items-center gap-1">
              <CheckCircle2 className="w-3 h-3 text-emerald-600" />
              <span>Implemented & Active</span>
            </span>
          </div>
          <p className="text-xs text-slate-500 leading-relaxed">
            Metabolic screening across 21 CDC variables. 32-dimensional PyTorch MLP, counterfactual marginal sensitivity analysis ($\Delta P$), and demographic subgroup fairness auditing.
          </p>
        </div>

        {/* Module 3: Multi-Disease */}
        <div className="bg-white rounded-3xl p-6 border-2 border-slate-200 border-dashed bg-slate-50/60 shadow-sm space-y-3">
          <div className="flex items-center justify-between">
            <span className="font-bold text-sm text-slate-800">🧬 Module 3: Multi-Disease Screening</span>
            <span className="px-2.5 py-1 bg-slate-200 text-slate-700 rounded-full text-[10px] font-extrabold uppercase tracking-wider flex items-center gap-1">
              <Clock className="w-3 h-3 text-slate-500" />
              <span>Planned / Future Work</span>
            </span>
          </div>
          <p className="text-xs text-slate-500 leading-relaxed">
            Multi-task latent representation learning for concurrent risk stratification across cardiometabolic and chronic kidney disease using UK Biobank multi-omics cohorts.
          </p>
        </div>

        {/* Module 4: ICU Decompensation */}
        <div className="bg-white rounded-3xl p-6 border-2 border-slate-200 border-dashed bg-slate-50/60 shadow-sm space-y-3">
          <div className="flex items-center justify-between">
            <span className="font-bold text-sm text-slate-800">📈 Module 4: ICU Decompensation (LSTM)</span>
            <span className="px-2.5 py-1 bg-slate-200 text-slate-700 rounded-full text-[10px] font-extrabold uppercase tracking-wider flex items-center gap-1">
              <Clock className="w-3 h-3 text-slate-500" />
              <span>Planned / Future Work</span>
            </span>
          </div>
          <p className="text-xs text-slate-500 leading-relaxed">
            Temporal Bidirectional LSTM / GRU networks for dynamic 24-hour hemodynamic decompensation prediction trained on continuous physiological telemetry (MIMIC-IV database).
          </p>
        </div>
      </div>
    </div>
  );
};
