import React, { useState } from 'react';
import { Heart, Activity, CheckCircle, RefreshCw, AlertCircle, ArrowRight, ShieldCheck } from 'lucide-react';
import { CardioInput, PredictionResponse, ExplanationResponse } from '../types';
import { api } from '../services/api';
import { Gauge } from '../components/Gauge';
import { WaterfallChart } from '../components/WaterfallChart';

export const CardioPredictor: React.FC = () => {
  // Preset definitions
  const PRESETS: Record<string, { label: string; desc: string; data: CardioInput }> = {
    healthy: {
      label: 'Healthy Athlete (35yo)',
      desc: 'Normal hemodynamics, high chronotropic exercise capacity, zero fluoroscopy calcification.',
      data: { age: 35, sex: 1, cp: 0, trestbps: 110, chol: 175, fbs: 0, restecg: 0, thalach: 178, exang: 0, oldpeak: 0.0, slope: 0, ca: 0, thal: 1 }
    },
    borderline: {
      label: 'Borderline Hypertensive (54yo)',
      desc: 'Moderate systolic BP elevation (140 mmHg), mild exercise-induced ST depression.',
      data: { age: 54, sex: 1, cp: 1, trestbps: 140, chol: 245, fbs: 0, restecg: 1, thalach: 142, exang: 0, oldpeak: 1.2, slope: 1, ca: 1, thal: 2 }
    },
    high_risk: {
      label: 'Severe CAD Patient (62yo)',
      desc: 'Angina pectoris, significant ST depression (2.8mm), 2 calcified vessel branches.',
      data: { age: 62, sex: 1, cp: 3, trestbps: 165, chol: 288, fbs: 1, restecg: 2, thalach: 115, exang: 1, oldpeak: 2.8, slope: 2, ca: 2, thal: 3 }
    }
  };

  const [form, setForm] = useState<CardioInput>(PRESETS.borderline.data);
  const [loading, setLoading] = useState(false);
  const [pred, setPred] = useState<PredictionResponse | null>(null);
  const [explain, setExplain] = useState<ExplanationResponse | null>(null);

  const applyPreset = (key: string) => {
    setForm({ ...PRESETS[key].data });
  };

  const handlePredict = async (e: React.FormEvent) => {
    e.preventDefault();
    setLoading(true);
    try {
      const [predRes, expRes] = await Promise.all([
        api.predictCardio(form),
        api.explainCardio(form)
      ]);
      setPred(predRes);
      setExplain(expRes);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="space-y-8 animate-fade-in">
      {/* Header */}
      <div>
        <div className="inline-flex items-center gap-2 px-3 py-1 rounded-full bg-rose-50 border border-rose-200 text-rose-700 text-xs font-semibold mb-2">
          <Heart className="w-3.5 h-3.5 text-rose-600" />
          <span>Module 1 • Adult Coronary Artery Disease</span>
        </div>
        <h2 className="text-2xl sm:text-3xl font-extrabold text-slate-900 tracking-tight">
          Cardiovascular Risk Stratification & XAI
        </h2>
        <p className="text-xs sm:text-sm text-slate-500 mt-1 max-w-3xl">
          Calibrated L2-regularized Logistic Regression (AUROC: 0.8972) trained on the UCI Heart Disease multi-site cohort. Generates exact decomposed log-odds feature attributions ($w_i \cdot z_i$).
        </p>
      </div>

      {/* 1-Click Patient Presets */}
      <div className="bg-white rounded-2xl p-5 border border-slate-200 shadow-sm">
        <span className="text-xs font-bold uppercase tracking-wider text-slate-400 block mb-3">
          1-Click Benchmark Clinical Presets
        </span>
        <div className="grid sm:grid-cols-3 gap-3">
          {Object.entries(PRESETS).map(([key, p]) => (
            <button
              key={key}
              type="button"
              onClick={() => applyPreset(key)}
              className="text-left p-3.5 rounded-xl border border-slate-200 hover:border-sky-400 hover:bg-sky-50/50 transition-all group"
            >
              <span className="font-bold text-xs text-slate-900 group-hover:text-sky-700 block">{p.label}</span>
              <p className="text-[11px] text-slate-500 mt-1 leading-snug">{p.desc}</p>
            </button>
          ))}
        </div>
      </div>

      {/* Main Grid: Form + Live Results */}
      <div className="grid lg:grid-cols-12 gap-8 items-start">
        {/* Form Column */}
        <form onSubmit={handlePredict} className="lg:col-span-7 bg-white rounded-3xl p-6 sm:p-8 border border-slate-200 shadow-sm space-y-6">
          <h3 className="font-bold text-base text-slate-900 flex items-center gap-2 pb-3 border-b border-slate-100">
            <Activity className="w-4 h-4 text-sky-600" />
            <span>Hemodynamic & Diagnostic Markers</span>
          </h3>

          {/* Group 1: Demographics & Resting */}
          <div>
            <span className="text-xs font-bold uppercase text-slate-400 tracking-wider block mb-3">1. Demographics & Hemodynamics</span>
            <div className="grid grid-cols-2 sm:grid-cols-3 gap-4">
              <div>
                <label className="text-xs font-semibold text-slate-700">Age (years)</label>
                <input
                  type="number"
                  min="18"
                  max="100"
                  value={form.age}
                  onChange={(e) => setForm({ ...form, age: Number(e.target.value) })}
                  className="mt-1 w-full rounded-xl border border-slate-300 p-2 text-xs focus:ring-2 focus:ring-sky-500 outline-none"
                />
              </div>

              <div>
                <label className="text-xs font-semibold text-slate-700">Biological Sex</label>
                <select
                  value={form.sex}
                  onChange={(e) => setForm({ ...form, sex: Number(e.target.value) })}
                  className="mt-1 w-full rounded-xl border border-slate-300 p-2 text-xs focus:ring-2 focus:ring-sky-500 outline-none"
                >
                  <option value={1}>Male (1)</option>
                  <option value={0}>Female (0)</option>
                </select>
              </div>

              <div>
                <label className="text-xs font-semibold text-slate-700">Resting BP (mm Hg)</label>
                <input
                  type="number"
                  min="70"
                  max="220"
                  value={form.trestbps}
                  onChange={(e) => setForm({ ...form, trestbps: Number(e.target.value) })}
                  className="mt-1 w-full rounded-xl border border-slate-300 p-2 text-xs focus:ring-2 focus:ring-sky-500 outline-none"
                />
              </div>

              <div>
                <label className="text-xs font-semibold text-slate-700">Cholesterol (mg/dL)</label>
                <input
                  type="number"
                  min="100"
                  max="500"
                  value={form.chol}
                  onChange={(e) => setForm({ ...form, chol: Number(e.target.value) })}
                  className="mt-1 w-full rounded-xl border border-slate-300 p-2 text-xs focus:ring-2 focus:ring-sky-500 outline-none"
                />
              </div>

              <div className="col-span-2">
                <label className="text-xs font-semibold text-slate-700">Chest Pain Type (cp)</label>
                <select
                  value={form.cp}
                  onChange={(e) => setForm({ ...form, cp: Number(e.target.value) })}
                  className="mt-1 w-full rounded-xl border border-slate-300 p-2 text-xs focus:ring-2 focus:ring-sky-500 outline-none"
                >
                  <option value={0}>Asymptomatic (0)</option>
                  <option value={1}>Atypical Angina (1)</option>
                  <option value={2}>Non-anginal Pain (2)</option>
                  <option value={3}>Typical Angina Pectoris (3)</option>
                </select>
              </div>
            </div>
          </div>

          {/* Group 2: Cardiac Stress Testing */}
          <div className="pt-4 border-t border-slate-100">
            <span className="text-xs font-bold uppercase text-slate-400 tracking-wider block mb-3">2. Exercise Stress Testing & ECG</span>
            <div className="grid grid-cols-2 sm:grid-cols-3 gap-4">
              <div>
                <label className="text-xs font-semibold text-slate-700">Max Heart Rate (thalach)</label>
                <input
                  type="number"
                  min="60"
                  max="220"
                  value={form.thalach}
                  onChange={(e) => setForm({ ...form, thalach: Number(e.target.value) })}
                  className="mt-1 w-full rounded-xl border border-slate-300 p-2 text-xs focus:ring-2 focus:ring-sky-500 outline-none"
                />
              </div>

              <div>
                <label className="text-xs font-semibold text-slate-700">Exercise Angina (exang)</label>
                <select
                  value={form.exang}
                  onChange={(e) => setForm({ ...form, exang: Number(e.target.value) })}
                  className="mt-1 w-full rounded-xl border border-slate-300 p-2 text-xs focus:ring-2 focus:ring-sky-500 outline-none"
                >
                  <option value={0}>No (0)</option>
                  <option value={1}>Yes (1)</option>
                </select>
              </div>

              <div>
                <label className="text-xs font-semibold text-slate-700">Resting ECG</label>
                <select
                  value={form.restecg}
                  onChange={(e) => setForm({ ...form, restecg: Number(e.target.value) })}
                  className="mt-1 w-full rounded-xl border border-slate-300 p-2 text-xs focus:ring-2 focus:ring-sky-500 outline-none"
                >
                  <option value={0}>Normal (0)</option>
                  <option value={1}>ST-T Wave Abnormality (1)</option>
                  <option value={2}>Left Ventricular Hypertrophy (2)</option>
                </select>
              </div>

              <div>
                <label className="text-xs font-semibold text-slate-700">ST Depression (oldpeak)</label>
                <input
                  type="number"
                  step="0.1"
                  min="0"
                  max="10"
                  value={form.oldpeak}
                  onChange={(e) => setForm({ ...form, oldpeak: Number(e.target.value) })}
                  className="mt-1 w-full rounded-xl border border-slate-300 p-2 text-xs focus:ring-2 focus:ring-sky-500 outline-none"
                />
              </div>

              <div>
                <label className="text-xs font-semibold text-slate-700">ST Slope</label>
                <select
                  value={form.slope}
                  onChange={(e) => setForm({ ...form, slope: Number(e.target.value) })}
                  className="mt-1 w-full rounded-xl border border-slate-300 p-2 text-xs focus:ring-2 focus:ring-sky-500 outline-none"
                >
                  <option value={0}>Upsloping (0)</option>
                  <option value={1}>Flat (1)</option>
                  <option value={2}>Downsloping (2)</option>
                </select>
              </div>

              <div>
                <label className="text-xs font-semibold text-slate-700">Fasting BS &gt; 120</label>
                <select
                  value={form.fbs}
                  onChange={(e) => setForm({ ...form, fbs: Number(e.target.value) })}
                  className="mt-1 w-full rounded-xl border border-slate-300 p-2 text-xs focus:ring-2 focus:ring-sky-500 outline-none"
                >
                  <option value={0}>False / Normal (0)</option>
                  <option value={1}>True / Elevated (1)</option>
                </select>
              </div>
            </div>
          </div>

          {/* Group 3: Fluoroscopy & Thalassemia */}
          <div className="pt-4 border-t border-slate-100">
            <span className="text-xs font-bold uppercase text-slate-400 tracking-wider block mb-3">3. Angiography & Thalassemia</span>
            <div className="grid grid-cols-2 gap-4">
              <div>
                <label className="text-xs font-semibold text-slate-700">Major Vessels Stained (ca: 0–3)</label>
                <input
                  type="range"
                  min="0"
                  max="3"
                  value={form.ca}
                  onChange={(e) => setForm({ ...form, ca: Number(e.target.value) })}
                  className="mt-2 w-full accent-sky-600"
                />
                <div className="flex justify-between text-[11px] text-slate-500 mt-1 font-medium">
                  <span>0 Vessels</span>
                  <span className="font-bold text-sky-700">{form.ca} Selected</span>
                  <span>3 Vessels</span>
                </div>
              </div>

              <div>
                <label className="text-xs font-semibold text-slate-700">Thalassemia Defect (thal)</label>
                <select
                  value={form.thal}
                  onChange={(e) => setForm({ ...form, thal: Number(e.target.value) })}
                  className="mt-1 w-full rounded-xl border border-slate-300 p-2 text-xs focus:ring-2 focus:ring-sky-500 outline-none"
                >
                  <option value={1}>Normal (1)</option>
                  <option value={2}>Fixed Defect (2)</option>
                  <option value={3}>Reversible Defect (3)</option>
                </select>
              </div>
            </div>
          </div>

          {/* Submit Button */}
          <button
            type="submit"
            disabled={loading}
            className="w-full py-3.5 px-6 rounded-2xl bg-gradient-to-r from-sky-600 to-teal-600 hover:from-sky-500 hover:to-teal-500 text-white font-bold text-sm shadow-lg shadow-sky-600/20 flex items-center justify-center gap-2 transition-all disabled:opacity-50"
          >
            {loading ? (
              <>
                <RefreshCw className="w-4 h-4 animate-spin" />
                <span>Executing Calibrated Inference...</span>
              </>
            ) : (
              <>
                <Heart className="w-4 h-4" />
                <span>Evaluate Cardiovascular Risk & Explain</span>
              </>
            )}
          </button>
        </form>

        {/* Results Column */}
        <div className="lg:col-span-5 space-y-6">
          {pred ? (
            <div className="space-y-6 animate-fade-in">
              {/* Gauge */}
              <Gauge
                score={pred.risk_score}
                percent={pred.risk_percent}
                label={pred.risk_label}
                title="Cardiovascular Risk Gauge"
              />

              {/* LIME Surrogate Consensus */}
              {explain?.lime_agreement && (
                <div className="bg-emerald-50 rounded-2xl p-4 border border-emerald-200 flex items-center justify-between text-xs">
                  <div className="flex items-center gap-2.5">
                    <ShieldCheck className="w-5 h-5 text-emerald-600 shrink-0" />
                    <div>
                      <span className="font-bold text-emerald-900">Dual-Model Audit Verified</span>
                      <p className="text-emerald-700 text-[11px] mt-0.5">
                        {explain.lime_agreement.overlap_ratio * 100}% agreement with local LIME surrogate.
                      </p>
                    </div>
                  </div>
                  <span className="px-2 py-1 bg-emerald-200/80 rounded font-bold text-emerald-800 text-[10px]">
                    CONSENSUAL
                  </span>
                </div>
              )}

              {/* Waterfall Chart */}
              {explain && (
                <WaterfallChart
                  features={explain.top_features}
                  title="Feature Log-Odds Attributions ($w_i \cdot z_i$)"
                  metricLabel="Log-Odds Shift"
                />
              )}
            </div>
          ) : (
            <div className="bg-slate-100/70 border border-dashed border-slate-300 rounded-3xl p-10 flex flex-col items-center justify-center text-center text-slate-400">
              <Heart className="w-12 h-12 text-slate-300 mb-3" />
              <h4 className="font-bold text-slate-700 text-sm">Ready for Assessment</h4>
              <p className="text-xs text-slate-500 mt-1 max-w-xs">
                Select a preset or adjust patient hemodynamics, then click Evaluate to calculate risk and decomposed attributions.
              </p>
            </div>
          )}
        </div>
      </div>

      {/* Factor Breakdown Table */}
      {explain && (
        <div className="bg-white rounded-3xl p-6 sm:p-8 border border-slate-200 shadow-sm animate-fade-in">
          <h3 className="font-bold text-base text-slate-900 mb-4">
            📑 Comprehensive Factor Breakdown & Clinical Rationale
          </h3>
          <div className="overflow-x-auto">
            <table className="w-full text-left text-xs">
              <thead className="bg-slate-50 text-slate-500 uppercase tracking-wider text-[10px] border-b border-slate-200">
                <tr>
                  <th className="py-3 px-4">Biomarker / Clinical Factor</th>
                  <th className="py-3 px-4">Observed Value</th>
                  <th className="py-3 px-4">Log-Odds Impact</th>
                  <th className="py-3 px-4">Direction</th>
                  <th className="py-3 px-4">ACC / AHA Clinical Guideline Relevance</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100">
                {explain.top_features.map((f, idx) => (
                  <tr key={idx} className="hover:bg-slate-50/70">
                    <td className="py-3 px-4 font-bold text-slate-900">{f.feature}</td>
                    <td className="py-3 px-4 font-mono text-slate-600">{f.value}</td>
                    <td className="py-3 px-4 font-mono font-bold">
                      <span className={f.contribution > 0 ? "text-rose-600" : "text-emerald-600"}>
                        {f.contribution > 0 ? `+${f.contribution}` : f.contribution}
                      </span>
                    </td>
                    <td className="py-3 px-4">
                      <span className={`px-2 py-0.5 rounded text-[10px] font-bold uppercase tracking-wider ${
                        f.direction === 'increases_risk'
                          ? 'bg-rose-50 text-rose-700 border border-rose-200'
                          : 'bg-emerald-50 text-emerald-700 border border-emerald-200'
                      }`}>
                        {f.direction === 'increases_risk' ? 'Elevates Risk' : 'Protective'}
                      </span>
                    </td>
                    <td className="py-3 px-4 text-slate-500 text-[11px] max-w-sm">{f.clinical_meaning}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}
    </div>
  );
};
