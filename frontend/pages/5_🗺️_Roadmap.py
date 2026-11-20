import sys
import os

# Ensure repository root is on sys.path
ROOT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
if ROOT_DIR not in sys.path:
    sys.path.insert(0, ROOT_DIR)

import streamlit as st
from frontend.components import render_disclaimer

st.set_page_config(page_title="Project Roadmap - HealthGuard AI", page_icon="🗺️", layout="wide")

st.title("🗺️ Development Roadmap & Architectural Evolution")
st.markdown(
    "Long-term engineering and clinical research roadmap for **HealthGuard AI**. "
    "In accordance with strict clinical integrity rules, all planned modules are explicitly labeled and never faked or populated with synthetic shortcuts."
)

render_disclaimer()

st.markdown("### 🧭 Project Scope Matrix")

col1, col2 = st.columns(2)

with col1:
    st.markdown(
        """
        <div style="border: 2px solid #22c55e; border-radius: 8px; padding: 20px; background-color: #f0fdf4; margin-bottom: 20px;">
            <div style="display: flex; justify-content: space-between; align-items: center;">
                <h3 style="margin: 0; color: #15803d;">🫀 Module 1: Cardiovascular Disease Risk</h3>
                <span style="background-color: #22c55e; color: white; padding: 4px 12px; border-radius: 12px; font-weight: bold; font-size: 12px;">IMPLEMENTED & ACTIVE</span>
            </div>
            <p style="color: #166534; font-size: 14px; margin-top: 10px;">
                Stratifies adult coronary artery disease risk from clinical hemodynamics and cardiac stress markers.
            </p>
            <ul style="color: #14532d; font-size: 13.5px; line-height: 1.6;">
                <li><strong>Algorithm:</strong> Calibrated L2 Logistic Regression (CV AUROC: 0.8809)</li>
                <li><strong>Dataset:</strong> UCI Heart Disease Repository (4 international sites) & Framingham</li>
                <li><strong>Audit Status:</strong> External site generalization evaluated (Cleveland → Hungarian)</li>
                <li><strong>Explainability:</strong> Decomposed log-odds feature attributions & LIME local surrogates</li>
                <li><strong>Endpoint:</strong> <code>/predict/cardio</code>, <code>/explain/cardio</code></li>
            </ul>
        </div>
        """,
        unsafe_allow_html=True
    )

    st.markdown(
        """
        <div style="border: 2px solid #22c55e; border-radius: 8px; padding: 20px; background-color: #f0fdf4;">
            <div style="display: flex; justify-content: space-between; align-items: center;">
                <h3 style="margin: 0; color: #15803d;">🩸 Module 2: Type-2 Diabetes Risk</h3>
                <span style="background-color: #22c55e; color: white; padding: 4px 12px; border-radius: 12px; font-weight: bold; font-size: 12px;">IMPLEMENTED & ACTIVE</span>
            </div>
            <p style="color: #166534; font-size: 14px; margin-top: 10px;">
                Population-level metabolic risk stratification from lifestyle behaviors and epidemiological surveys.
            </p>
            <ul style="color: #14532d; font-size: 13.5px; line-height: 1.6;">
                <li><strong>Algorithm:</strong> PyTorch Multi-Layer Perceptron (CV AUROC: 0.8229)</li>
                <li><strong>Dataset:</strong> CDC BRFSS (50,000 participant stratified cohort)</li>
                <li><strong>Audit Status:</strong> Demographic subgroup fairness audited across Sex and Age strata</li>
                <li><strong>Explainability:</strong> Marginal counterfactual feature impact against normal reference baseline</li>
                <li><strong>Endpoint:</strong> <code>/predict/diabetes</code>, <code>/explain/diabetes</code></li>
            </ul>
        </div>
        """,
        unsafe_allow_html=True
    )

with col2:
    st.markdown(
        """
        <div style="border: 2px dashed #94a3b8; border-radius: 8px; padding: 20px; background-color: #f8fafc; margin-bottom: 20px;">
            <div style="display: flex; justify-content: space-between; align-items: center;">
                <h3 style="margin: 0; color: #475569;">🧬 Module 3: Early Multi-Disease Biomarker Screening</h3>
                <span style="background-color: #cbd5e1; color: #334155; padding: 4px 12px; border-radius: 12px; font-weight: bold; font-size: 12px;">PLANNED / FUTURE WORK</span>
            </div>
            <p style="color: #64748b; font-size: 14px; margin-top: 10px;">
                Multi-task deep representation learning for simultaneous early detection of comorbid chronic conditions.
            </p>
            <ul style="color: #64748b; font-size: 13.5px; line-height: 1.6;">
                <li><strong>Planned Architecture:</strong> Shared multi-task latent representations with disease-specific heads</li>
                <li><strong>Target Conditions:</strong> Chronic Kidney Disease (CKD), Non-Alcoholic Fatty Liver Disease (NAFLD), Metabolic Syndrome</li>
                <li><strong>Target Cohorts:</strong> UK Biobank metabolomic and proteomic blood panel integration</li>
                <li><strong>Research Goal:</strong> Detect subclinical metabolic dysregulation 3–5 years prior to clinical symptom onset</li>
                <li><strong>Status:</strong> Protocol design & cohort acquisition. No placeholder predictions used.</li>
            </ul>
        </div>
        """,
        unsafe_allow_html=True
    )

    st.markdown(
        """
        <div style="border: 2px dashed #94a3b8; border-radius: 8px; padding: 20px; background-color: #f8fafc;">
            <div style="display: flex; justify-content: space-between; align-items: center;">
                <h3 style="margin: 0; color: #475569;">⏱️ Module 4: ICU Deterioration & Decompensation</h3>
                <span style="background-color: #cbd5e1; color: #334155; padding: 4px 12px; border-radius: 12px; font-weight: bold; font-size: 12px;">PLANNED / FUTURE WORK</span>
            </div>
            <p style="color: #64748b; font-size: 14px; margin-top: 10px;">
                High-frequency continuous temporal modeling of physiologic trajectories in critical care units.
            </p>
            <ul style="color: #64748b; font-size: 13.5px; line-height: 1.6;">
                <li><strong>Planned Architecture:</strong> Bidirectional Long Short-Term Memory (BiLSTM) with temporal attention mechanisms</li>
                <li><strong>Target Conditions:</strong> Septic shock onset (Sepsis-3 definition), acute respiratory distress (ARDS), hemodynamic collapse</li>
                <li><strong>Target Cohorts:</strong> MIMIC-IV and eICU Collaborative Research Databases</li>
                <li><strong>Research Goal:</strong> Provide a 4-to-6 hour advance warning window before overt clinical decompensation</li>
                <li><strong>Status:</strong> Temporal preprocessing pipeline under design. No synthetic LSTM stubs deployed.</li>
            </ul>
        </div>
        """,
        unsafe_allow_html=True
    )

st.markdown("---")

st.markdown("### 📅 Implementation Phases")

steps = [
    {
        "phase": "Phase 1: Rigorous Baseline & Preprocessing",
        "status": "COMPLETED",
        "details": "Implemented zero-leakage stratified splits, implausible zero handling (e.g. glucose=0, BP=0 as NaN), and scikit-learn ColumnTransformer pipelines."
    },
    {
        "phase": "Phase 2: Model Comparison & Explainability",
        "status": "COMPLETED",
        "details": "Trained 4 model families per module (LogReg, Random Forest, XGBoost, PyTorch MLP), calibrated probabilities, and generated SHAP & LIME local attributions."
    },
    {
        "phase": "Phase 3: Robust FastAPI Backend & SQLite Logging",
        "status": "COMPLETED",
        "details": "Built asynchronous REST endpoints (/predict, /explain, /models, /health), strict Pydantic clinical range validation, and SQLite SQLAlchemy audit persistence."
    },
    {
        "phase": "Phase 4: Interactive Streamlit Clinical Dashboard",
        "status": "COMPLETED",
        "details": "Created multi-page interactive web interface with risk probability gauges, explainability waterfalls, model card governance, and benchmark comparisons."
    },
    {
        "phase": "Phase 5: Module 3 — Multi-Disease Biomarker Screening",
        "status": "PLANNED (Future Milestone)",
        "details": "Pending multi-omic cohort data access agreements. Will incorporate multi-task representation learning across comorbid metabolic targets."
    },
    {
        "phase": "Phase 6: Module 4 — ICU Temporal Vital Monitoring (LSTM)",
        "status": "PLANNED (Future Milestone)",
        "details": "Pending PhysioNet MIMIC-IV credentialing. Will implement continuous time-series modeling for real-time deterioration alerts."
    }
]

for s in steps:
    is_done = "COMPLETED" in s["status"]
    icon = "✅" if is_done else "⏳"
    badge_color = "#22c55e" if is_done else "#94a3b8"
    st.markdown(
        f"""
        <div style="display: flex; align-items: flex-start; margin-bottom: 15px; padding: 12px; border-radius: 6px; background-color: {'#ffffff' if is_done else '#f8fafc'}; border-left: 4px solid {badge_color}; box-shadow: 0 1px 3px rgba(0,0,0,0.05);">
            <div style="font-size: 20px; margin-right: 12px;">{icon}</div>
            <div>
                <strong style="color: #1e293b; font-size: 15px;">{s['phase']}</strong>
                <span style="background-color: {'#dcfce7' if is_done else '#e2e8f0'}; color: {'#166534' if is_done else '#475569'}; padding: 2px 8px; border-radius: 10px; font-size: 11px; font-weight: bold; margin-left: 8px;">{s['status']}</span>
                <p style="margin: 4px 0 0 0; color: #64748b; font-size: 13.5px;">{s['details']}</p>
            </div>
        </div>
        """,
        unsafe_allow_html=True
    )
