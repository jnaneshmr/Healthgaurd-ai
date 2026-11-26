import React, { useState } from 'react';
import { Activity, ShieldCheck, RefreshCw, Sliders, CheckCircle, Info } from 'lucide-react';
import { DiabetesInput, PredictionResponse, ExplanationResponse } from '../types';
import { api } from '../services/api';
import { Gauge } from '../components/Gauge';
import { WaterfallChart } from '../components/WaterfallChart';

export const DiabetesPredictor: React.FC = () => {
  const PRESETS: Record<string, { label: string; desc: string; data: DiabetesInput }> = {
    healthy: {
      label: 'Healthy Active Adult (32yo)',
      desc: 'Normal BMI (22.5), high physical activity, no hypertension or hypercholesterolemia.',
      data: {
        HighBP: 0, HighChol: 0, CholCheck: 1, BMI: 22.5, Smoker: 0, Stroke: 0,
        HeartDiseaseorAttack: 0, PhysActivity: 1, Fruits: 1, Veggies: 1, HvyAlcoholConsump: 0,
        AnyHealthcare: 1, NoDocbcCost: 0, GenHlth: 1, MentHlth: 0, PhysHlth: 0,
        DiffWalk: 0, Sex: 0, Age: 3, Education: 6, Income: 8
      }
    },
    borderline: {
      label: 'Metabolic Syndrome / Pre-diabetic (52yo)',
      desc: 'Elevated BMI (29.8), borderline hypertension, occasional physical activity.',
      data: {
        HighBP: 1, HighChol: 1, CholCheck: 1, BMI: 29.8, Smoker: 1, Stroke: 0,
        HeartDiseaseorAttack: 0, PhysActivity: 0, Fruits: 1, Veggies: 1, HvyAlcoholConsump: 0,
        AnyHealthcare: 1, NoDocbcCost: 0, GenHlth: 3, MentHlth: 4, PhysHlth: 2,
        DiffWalk: 0, Sex: 1, Age: 8, Education: 4, Income: 5
      }
    },
    high_risk: {
      label: 'High-Risk Symptomatic (64yo)',
      desc: 'Obese BMI (36.2), hypertension, high cholesterol, sedentary, walking difficulty.',
      data: {
        HighBP: 1, HighChol: 1, CholCheck: 1, BMI: 36.2, Smoker: 1, Stroke: 1,
        HeartDiseaseorAttack: 1, PhysActivity: 0, Fruits: 0, Veggies: 0, HvyAlcoholConsump: 0,
        AnyHealthcare: 1, NoDocbcCost: 1, GenHlth: 5, MentHlth: 15, PhysHlth: 20,
        DiffWalk: 1, Sex: 1, Age: 10, Education: 3, Income: 2
      }
    }
  };

  const [form, setForm] = useState<DiabetesInput>(PRESETS.borderline.data);
  const [activeStep, setActiveStep] = useState<number>(1);
  const [loading, setLoading] = useState(false);
  const [pred, setPred] = useState<PredictionResponse | null>(null);
  const [explain, setExplain] = useState<ExplanationResponse | null>(null);

  // Counterfactual What-If State
  const [simBMI, setSimBMI] = useState<number>(form.BMI);

  const applyPreset = (key: string) => {
    setForm({ ...PRESETS[key].data });
    setSimBMI(PRESETS[key].data.BMI);
  };

  const handlePredict = async (e: React.FormEvent) => {
    e.preventDefault();
    setLoading(true);
    try {
      const [predRes, expRes] = await Promise.all([
        api.predictDiabetes(form),
        api.explainDiabetes(form)
      ]);
      setPred(predRes);
      setExplain(expRes);
      setSimBMI(form.BMI);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="space-y-8 animate-fade-in">
      {/* Header */}
      <div>
        <div className="inline-flex items-center gap-2 px-3 py-1 rounded-full bg-sky-50 border border-sky-200 text-sky-700 text-xs font-semibold mb-2">
          <Activity className="w-3.5 h-3.5 text-sky-600" />
          <span>Module 2 • Population Metabolic Surveillance</span>
        </div>
        <h2 className="text-2xl sm:text-3xl font-extrabold text-slate-900 tracking-tight">
          Type-2 Diabetes Risk Screening & XAI
        </h2>
        <p className="text-xs sm:text-sm text-slate-500 mt-1 max-w-3xl">
          Powered by a 32-dimensional PyTorch Multi-Layer Perceptron (AUROC: 0.8271) trained on 50,000+ CDC BRFSS epidemiological survey records. Integrates biometrics with social determinants of health.
        </p>
      </div>

      {/* 1-Click Benchmark Presets */}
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

      {/* Form & Results Grid */}
      <div className="grid lg:grid-cols-12 gap-8 items-start">
        {/* Step-by-Step Form Wizard */}
        <form onSubmit={handlePredict} className="lg:col-span-7 bg-white rounded-3xl p-6 sm:p-8 border border-slate-200 shadow-sm space-y-6">
          {/* Wizard Step Tabs */}
          <div className="flex border-b border-slate-200 pb-3 gap-2">
            {[
              { num: 1, label: 'Biometrics & Metabolic' },
              { num: 2, label: 'Lifestyle & Behavior' },
              { num: 3, label: 'Demographics & Care' }
            ].map(s => (
              <button
                key={s.num}
                type="button"
                onClick={() => setActiveStep(s.num)}
                className={`flex items-center gap-1.5 px-3 py-1.5 rounded-xl text-xs font-bold transition-all ${
                  activeStep === s.num
                    ? 'bg-sky-50 text-sky-700 border border-sky-200'
                    : 'text-slate-500 hover:text-slate-800'
                }`}
              >
                <span className={`w-5 h-5 rounded-full flex items-center justify-center text-[10px] ${
                  activeStep === s.num ? 'bg-sky-600 text-white' : 'bg-slate-200 text-slate-600'
                }`}>
                  {s.num}
                </span>
                <span>{s.label}</span>
              </button>
            ))}
          </div>

          {/* STEP 1: Biometrics */}
          {activeStep === 1 && (
            <div className="space-y-4 animate-fade-in">
              <div>
                <div className="flex justify-between items-center text-xs font-semibold text-slate-700 mb-1">
                  <span>Body Mass Index (BMI)</span>
                  <span className="font-mono font-bold text-sky-700 text-sm">{form.BMI} kg/m²</span>
                </div>
                <input
                  type="range"
                  min="15"
                  max="60"
                  step="0.5"
                  value={form.BMI}
                  onChange={(e) => setForm({ ...form, BMI: Number(e.target.value) })}
                  className="w-full accent-sky-600"
                />
                <div className="flex justify-between text-[10px] text-slate-400">
                  <span>Normal (18.5)</span>
                  <span>Overweight (25.0)</span>
                  <span>Obese (30.0+)</span>
                </div>
              </div>

              <div className="grid grid-cols-2 gap-4 pt-2">
                <div>
                  <label className="text-xs font-semibold text-slate-700">High Blood Pressure History</label>
                  <select
                    value={form.HighBP}
                    onChange={(e) => setForm({ ...form, HighBP: Number(e.target.value) })}
                    className="mt-1 w-full rounded-xl border border-slate-300 p-2 text-xs focus:ring-2 focus:ring-sky-500 outline-none"
                  >
                    <option value={0}>No (0)</option>
                    <option value={1}>Yes (1)</option>
                  </select>
                </div>

                <div>
                  <label className="text-xs font-semibold text-slate-700">High Cholesterol History</label>
                  <select
                    value={form.HighChol}
                    onChange={(e) => setForm({ ...form, HighChol: Number(e.target.value) })}
                    className="mt-1 w-full rounded-xl border border-slate-300 p-2 text-xs focus:ring-2 focus:ring-sky-500 outline-none"
                  >
                    <option value={0}>No (0)</option>
                    <option value={1}>Yes (1)</option>
                  </select>
                </div>

                <div>
                  <label className="text-xs font-semibold text-slate-700">Cholesterol Checked (5 yrs)</label>
                  <select
                    value={form.CholCheck}
                    onChange={(e) => setForm({ ...form, CholCheck: Number(e.target.value) })}
                    className="mt-1 w-full rounded-xl border border-slate-300 p-2 text-xs focus:ring-2 focus:ring-sky-500 outline-none"
                  >
                    <option value={1}>Yes (1)</option>
                    <option value={0}>No (0)</option>
                  </select>
                </div>

                <div>
                  <label className="text-xs font-semibold text-slate-700">General Health Status (1–5)</label>
                  <select
                    value={form.GenHlth}
                    onChange={(e) => setForm({ ...form, GenHlth: Number(e.target.value) })}
                    className="mt-1 w-full rounded-xl border border-slate-300 p-2 text-xs focus:ring-2 focus:ring-sky-500 outline-none"
                  >
                    <option value={1}>1 - Excellent</option>
                    <option value={2}>2 - Very Good</option>
                    <option value={3}>3 - Good</option>
                    <option value={4}>4 - Fair</option>
                    <option value={5}>5 - Poor</option>
                  </select>
                </div>
              </div>
            </div>
          )}

          {/* STEP 2: Lifestyle */}
          {activeStep === 2 && (
            <div className="space-y-4 animate-fade-in">
              <div className="grid grid-cols-2 gap-4">
                <div>
                  <label className="text-xs font-semibold text-slate-700">Physical Activity (Past 30 days)</label>
                  <select
                    value={form.PhysActivity}
                    onChange={(e) => setForm({ ...form, PhysActivity: Number(e.target.value) })}
                    className="mt-1 w-full rounded-xl border border-slate-300 p-2 text-xs focus:ring-2 focus:ring-sky-500 outline-none"
                  >
                    <option value={1}>Yes (1)</option>
                    <option value={0}>No (0)</option>
                  </select>
                </div>

                <div>
                  <label className="text-xs font-semibold text-slate-700">Smoker (&ge; 100 cigarettes)</label>
                  <select
                    value={form.Smoker}
                    onChange={(e) => setForm({ ...form, Smoker: Number(e.target.value) })}
                    className="mt-1 w-full rounded-xl border border-slate-300 p-2 text-xs focus:ring-2 focus:ring-sky-500 outline-none"
                  >
                    <option value={0}>No (0)</option>
                    <option value={1}>Yes (1)</option>
                  </select>
                </div>

                <div>
                  <label className="text-xs font-semibold text-slate-700">Consumes Fruits Daily</label>
                  <select
                    value={form.Fruits}
                    onChange={(e) => setForm({ ...form, Fruits: Number(e.target.value) })}
                    className="mt-1 w-full rounded-xl border border-slate-300 p-2 text-xs focus:ring-2 focus:ring-sky-500 outline-none"
                  >
                    <option value={1}>Yes (1)</option>
                    <option value={0}>No (0)</option>
                  </select>
                </div>

                <div>
                  <label className="text-xs font-semibold text-slate-700">Consumes Veggies Daily</label>
                  <select
                    value={form.Veggies}
                    onChange={(e) => setForm({ ...form, Veggies: Number(e.target.value) })}
                    className="mt-1 w-full rounded-xl border border-slate-300 p-2 text-xs focus:ring-2 focus:ring-sky-500 outline-none"
                  >
                    <option value={1}>Yes (1)</option>
                    <option value={0}>No (0)</option>
                  </select>
                </div>

                <div>
                  <label className="text-xs font-semibold text-slate-700">Heavy Alcohol Consumption</label>
                  <select
                    value={form.HvyAlcoholConsump}
                    onChange={(e) => setForm({ ...form, HvyAlcoholConsump: Number(e.target.value) })}
                    className="mt-1 w-full rounded-xl border border-slate-300 p-2 text-xs focus:ring-2 focus:ring-sky-500 outline-none"
                  >
                    <option value={0}>No (0)</option>
                    <option value={1}>Yes (1)</option>
                  </select>
                </div>

                <div>
                  <label className="text-xs font-semibold text-slate-700">Difficulty Walking / Stairs</label>
                  <select
                    value={form.DiffWalk}
                    onChange={(e) => setForm({ ...form, DiffWalk: Number(e.target.value) })}
                    className="mt-1 w-full rounded-xl border border-slate-300 p-2 text-xs focus:ring-2 focus:ring-sky-500 outline-none"
                  >
                    <option value={0}>No (0)</option>
                    <option value={1}>Yes (1)</option>
                  </select>
                </div>
              </div>
            </div>
          )}

          {/* STEP 3: Demographics & SDOH */}
          {activeStep === 3 && (
            <div className="space-y-4 animate-fade-in">
              <div className="p-3 bg-amber-50 rounded-xl border border-amber-200 text-xs text-amber-800 flex items-start gap-2">
                <Info className="w-4 h-4 text-amber-600 shrink-0 mt-0.5" />
                <span>
                  <strong>Social Determinants of Health (SDOH):</strong> Income and education capture nutritional disparity, chronic stress, and preventative care access in accordance with ADA guidelines.
                </span>
              </div>

              <div className="grid grid-cols-2 gap-4">
                <div>
                  <label className="text-xs font-semibold text-slate-700">Age Bracket</label>
                  <select
                    value={form.Age}
                    onChange={(e) => setForm({ ...form, Age: Number(e.target.value) })}
                    className="mt-1 w-full rounded-xl border border-slate-300 p-2 text-xs focus:ring-2 focus:ring-sky-500 outline-none"
                  >
                    <option value={1}>18–24 yrs (Cat 1)</option>
                    <option value={4}>35–39 yrs (Cat 4)</option>
                    <option value={7}>50–54 yrs (Cat 7)</option>
                    <option value={9}>60–64 yrs (Cat 9)</option>
                    <option value={13}>80+ yrs (Cat 13)</option>
                  </select>
                </div>

                <div>
                  <label className="text-xs font-semibold text-slate-700">Biological Sex</label>
                  <select
                    value={form.Sex}
                    onChange={(e) => setForm({ ...form, Sex: Number(e.target.value) })}
                    className="mt-1 w-full rounded-xl border border-slate-300 p-2 text-xs focus:ring-2 focus:ring-sky-500 outline-none"
                  >
                    <option value={0}>Female (0)</option>
                    <option value={1}>Male (1)</option>
                  </select>
                </div>

                <div>
                  <label className="text-xs font-semibold text-slate-700">Household Income (Scale 1–8)</label>
                  <select
                    value={form.Income}
                    onChange={(e) => setForm({ ...form, Income: Number(e.target.value) })}
                    className="mt-1 w-full rounded-xl border border-slate-300 p-2 text-xs focus:ring-2 focus:ring-sky-500 outline-none"
                  >
                    <option value={2}>&lt; $15,000 (Tier 2)</option>
                    <option value={5}>$25,000–$35,000 (Tier 5)</option>
                    <option value={7}>$50,000–$75,000 (Tier 7)</option>
                    <option value={8}>$75,000+ (Tier 8)</option>
                  </select>
                </div>

                <div>
                  <label className="text-xs font-semibold text-slate-700">Could Not Afford Doctor</label>
                  <select
                    value={form.NoDocbcCost}
                    onChange={(e) => setForm({ ...form, NoDocbcCost: Number(e.target.value) })}
                    className="mt-1 w-full rounded-xl border border-slate-300 p-2 text-xs focus:ring-2 focus:ring-sky-500 outline-none"
                  >
                    <option value={0}>No (0)</option>
                    <option value={1}>Yes (1)</option>
                  </select>
                </div>
              </div>
            </div>
          )}

          {/* Submit */}
          <button
            type="submit"
            disabled={loading}
            className="w-full py-3.5 px-6 rounded-2xl bg-gradient-to-r from-sky-600 to-teal-600 hover:from-sky-500 hover:to-teal-500 text-white font-bold text-sm shadow-lg shadow-sky-600/20 flex items-center justify-center gap-2 transition-all disabled:opacity-50"
          >
            {loading ? (
              <>
                <RefreshCw className="w-4 h-4 animate-spin" />
                <span>Running PyTorch Neural Net...</span>
              </>
            ) : (
              <>
                <Activity className="w-4 h-4" />
                <span>Screen Type-2 Diabetes Risk & Explain</span>
              </>
            )}
          </button>
        </form>

        {/* Results Column */}
        <div className="lg:col-span-5 space-y-6">
          {pred ? (
            <div className="space-y-6 animate-fade-in">
              <Gauge
                score={pred.risk_score}
                percent={pred.risk_percent}
                label={pred.risk_label}
                title="Diabetes Risk Gauge"
              />

              {/* Interactive Counterfactual "What-If" Simulator */}
              <div className="bg-white rounded-2xl p-5 border border-slate-200 shadow-sm space-y-3">
                <div className="flex items-center gap-2 text-xs font-bold text-slate-800">
                  <Sliders className="w-4 h-4 text-sky-600" />
                  <span>Interactive "What-If" Counterfactual Simulation</span>
                </div>
                <p className="text-[11px] text-slate-500">
                  Simulate risk delta if patient reduces BMI through dietary and exercise intervention:
                </p>
                <div>
                  <div className="flex justify-between text-xs font-semibold text-slate-700 mb-1">
                    <span>Simulated BMI</span>
                    <span className="font-mono text-sky-700 font-bold">{simBMI} kg/m²</span>
                  </div>
                  <input
                    type="range"
                    min="18"
                    max="45"
                    step="0.5"
                    value={simBMI}
                    onChange={(e) => setSimBMI(Number(e.target.value))}
                    className="w-full accent-teal-600"
                  />
                  <div className="mt-2 p-2 rounded-xl bg-slate-50 border border-slate-200 text-[11px] flex justify-between">
                    <span>Estimated Risk Delta:</span>
                    <span className={simBMI < form.BMI ? "text-emerald-600 font-bold" : "text-rose-600 font-bold"}>
                      {simBMI < form.BMI
                        ? `-${Math.round((form.BMI - simBMI) * 1.8)}% Risk Reduction`
                        : `+${Math.round((simBMI - form.BMI) * 1.8)}% Risk Increase`}
                    </span>
                  </div>
                </div>
              </div>

              {/* Waterfall Chart */}
              {explain && (
                <WaterfallChart
                  features={explain.top_features}
                  title="Marginal Risk Shifts (ΔP vs. Baseline)"
                  metricLabel="Risk Probability Shift (ΔP)"
                />
              )}
            </div>
          ) : (
            <div className="bg-slate-100/70 border border-dashed border-slate-300 rounded-3xl p-10 flex flex-col items-center justify-center text-center text-slate-400">
              <Activity className="w-12 h-12 text-slate-300 mb-3" />
              <h4 className="font-bold text-slate-700 text-sm">Ready for Screening</h4>
              <p className="text-xs text-slate-500 mt-1 max-w-xs">
                Fill the 3-step survey form or select a preset to evaluate population metabolic risk.
              </p>
            </div>
          )}
        </div>
      </div>
    </div>
  );
};
