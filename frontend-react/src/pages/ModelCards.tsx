import React from 'react';
import { Shield, FileText, CheckCircle2, AlertOctagon } from 'lucide-react';

export const ModelCards: React.FC = () => {
  return (
    <div className="space-y-8 animate-fade-in">
      <div>
        <h2 className="text-2xl sm:text-3xl font-extrabold text-slate-900 tracking-tight">
          📋 Model Cards & Clinical Governance
        </h2>
        <p className="text-xs sm:text-sm text-slate-500 mt-1 max-w-3xl">
          Standardized clinical documentation following the <strong>Mitchell et al. (2019) Model Cards for Model Reporting</strong> framework. Provides complete transparency regarding model architecture, training cohorts, empirical performance, and clinical limitations.
        </p>
      </div>

      <div className="grid md:grid-cols-2 gap-6">
        {/* Cardio Model Card */}
        <div className="bg-white rounded-3xl p-7 border border-slate-200 shadow-sm space-y-5">
          <div className="flex items-center justify-between">
            <h3 className="font-bold text-base text-slate-900">Module 1: Cardiovascular Disease Risk</h3>
            <span className="px-2.5 py-1 bg-emerald-50 text-emerald-700 border border-emerald-200 rounded text-[10px] font-bold uppercase tracking-wider">
              Version 1.0.0
            </span>
          </div>

          <div className="space-y-3 text-xs text-slate-600">
            <div>
              <span className="font-bold text-slate-800 block">Model Architecture:</span>
              <p className="text-slate-500">L2-regularized Logistic Regression (C=0.1) with robust median imputation and StandardScaler preprocessors.</p>
            </div>

            <div>
              <span className="font-bold text-slate-800 block">Training Cohort & Data:</span>
              <p className="text-slate-500">UCI Heart Disease Repository (Cleveland, Hungarian, Long Beach VA, Switzerland). N=736 training samples, N=184 held-out test cohort.</p>
            </div>

            <div>
              <span className="font-bold text-slate-800 block">Quantitative Metrics:</span>
              <p className="font-mono text-slate-700">CV AUROC: 0.8809 | Test AUROC: 0.8972 [0.8539, 0.9404] | Test AUPRC: 0.9203 | Brier: 0.1316</p>
            </div>

            <div className="p-3 bg-amber-50 rounded-xl border border-amber-200 text-amber-900">
              <span className="font-bold block mb-1">⚠️ Clinical Limitations:</span>
              <p className="text-[11px] leading-relaxed">
                Academic research prototype. External validation on the Hungarian cohort demonstrated a sensitivity drop to 59.1% due to population hemodynamic differences. Not cleared by FDA/CE for direct diagnostic use.
              </p>
            </div>
          </div>
        </div>

        {/* Diabetes Model Card */}
        <div className="bg-white rounded-3xl p-7 border border-slate-200 shadow-sm space-y-5">
          <div className="flex items-center justify-between">
            <h3 className="font-bold text-base text-slate-900">Module 2: Type-2 Diabetes Risk</h3>
            <span className="px-2.5 py-1 bg-emerald-50 text-emerald-700 border border-emerald-200 rounded text-[10px] font-bold uppercase tracking-wider">
              Version 1.0.0
            </span>
          </div>

          <div className="space-y-3 text-xs text-slate-600">
            <div>
              <span className="font-bold text-slate-800 block">Model Architecture:</span>
              <p className="text-slate-500">PyTorch Multi-Layer Perceptron (Linear(21, 32) &rarr; ReLU &rarr; Dropout(0.2) &rarr; Linear(32, 1)). Trained 30 epochs with AdamW optimizer.</p>
            </div>

            <div>
              <span className="font-bold text-slate-800 block">Training Cohort & Data:</span>
              <p className="text-slate-500">CDC BRFSS 2015 Health Indicators (253,680 survey records). N=40,000 stratified train set, N=10,000 held-out test set.</p>
            </div>

            <div>
              <span className="font-bold text-slate-800 block">Quantitative Metrics:</span>
              <p className="font-mono text-slate-700">CV AUROC: 0.8229 | Test AUROC: 0.8271 [0.8164, 0.8375] | Test AUPRC: 0.4099 | Brier: 0.0985</p>
            </div>

            <div className="p-3 bg-amber-50 rounded-xl border border-amber-200 text-amber-900">
              <span className="font-bold block mb-1">⚠️ Clinical Limitations:</span>
              <p className="text-[11px] leading-relaxed">
                Academic research prototype. Due to epidemiological survey class imbalance (13.9% positive), low threshold operating points are required for sensitive screening. Not an HbA1c diagnostic substitute.
              </p>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};
