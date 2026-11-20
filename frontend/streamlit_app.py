import sys
import os

# Ensure repository root is on sys.path regardless of execution directory
ROOT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if ROOT_DIR not in sys.path:
    sys.path.insert(0, ROOT_DIR)

import streamlit as st
import datetime
from frontend.components import render_disclaimer, DISCLAIMER_TEXT
from frontend.api_client import api_client

st.set_page_config(
    page_title="HealthGuard AI - Predictive Analytics & Explainability",
    page_icon="🏥",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Header
st.title("🏥 HealthGuard AI")
st.markdown("#### *Intelligent Predictive Healthcare Analytics Using ML, DL & Explainable AI*")

# Required Medical Research Disclaimer
render_disclaimer()

# Backend Health & Connectivity Check
health_data = api_client.get_health()
is_online = health_data.get("status") in ["healthy", "degraded"]

col_status1, col_status2, col_status3 = st.columns([2, 1, 1])

with col_status1:
    if is_online:
        models_loaded = health_data.get("models_loaded", [])
        st.success(f"🟢 **FastAPI Backend Connected** | Models Active: `{', '.join(models_loaded)}` | Database: `{health_data.get('database', 'unknown')}`")
    else:
        st.error(f"🔴 **FastAPI Backend Offline** (Could not connect to {api_client.base_url}). Start it using: `python -m uvicorn backend.app.main:app --port 8000`")

with col_status2:
    st.metric("System Version", "v1.0.0", delta="FastAPI")

with col_status3:
    st.metric(
        "API Health",
        health_data.get("status", "unknown").title(),
        delta=f"Database: {health_data.get('database', 'unknown')}",
    )

st.markdown("---")

# Overview Cards
st.subheader("Clinical Predictive Modules")

c1, c2 = st.columns(2)

with c1:
    st.markdown(
        """
        <div style="border: 1px solid #e0e0e0; border-radius: 8px; padding: 18px; background-color: #fafbfc; height: 100%;">
            <div style="display: flex; justify-content: space-between; align-items: center;">
                <h3 style="margin: 0; color: #1e3a8a;">🫀 Module 1: Cardiovascular Risk</h3>
                <span style="background-color: #dcfce7; color: #166534; padding: 3px 10px; border-radius: 12px; font-weight: bold; font-size: 12px;">ACTIVE</span>
            </div>
            <p style="color: #475569; font-size: 14px; margin-top: 10px;">
                Predicts coronary artery disease and cardiovascular risk using patient demographics, resting hemodynamics, and cardiac stress markers.
            </p>
            <ul style="font-size: 13px; color: #334155;">
                <li><strong>Dataset:</strong> UCI Heart Disease (Cleveland, Hungarian, VA, Switzerland) & Framingham</li>
                <li><strong>Model Architecture:</strong> Calibrated Logistic Regression (L2, C=0.1)</li>
                <li><strong>Performance:</strong> Test AUROC 0.897 (95% CI: 0.854 – 0.940), Brier Score: 0.132</li>
                <li><strong>Validation:</strong> Cross-site evaluated on Hungarian cohort to measure distribution shift.</li>
            </ul>
        </div>
        """,
        unsafe_allow_html=True
    )

with c2:
    st.markdown(
        """
        <div style="border: 1px solid #e0e0e0; border-radius: 8px; padding: 18px; background-color: #fafbfc; height: 100%;">
            <div style="display: flex; justify-content: space-between; align-items: center;">
                <h3 style="margin: 0; color: #1e3a8a;">🩸 Module 2: Type-2 Diabetes Risk</h3>
                <span style="background-color: #dcfce7; color: #166534; padding: 3px 10px; border-radius: 12px; font-weight: bold; font-size: 12px;">ACTIVE</span>
            </div>
            <p style="color: #475569; font-size: 14px; margin-top: 10px;">
                Stratifies 10-year type-2 diabetes risk based on metabolic indicators, lifestyle factors, and epidemiological demographics.
            </p>
            <ul style="font-size: 13px; color: #334155;">
                <li><strong>Dataset:</strong> CDC Behavioral Risk Factor Surveillance System (BRFSS 2015)</li>
                <li><strong>Model Architecture:</strong> PyTorch Multi-Layer Perceptron (MLP, 32-dim)</li>
                <li><strong>Performance:</strong> Test AUROC 0.827 (95% CI: 0.816 – 0.838), Brier Score: 0.098</li>
                <li><strong>Validation:</strong> Subgroup fairness audited across Sex and Age strata.</li>
            </ul>
        </div>
        """,
        unsafe_allow_html=True
    )

st.markdown("<br>", unsafe_allow_html=True)

c3, c4 = st.columns(2)

with c3:
    st.markdown(
        """
        <div style="border: 1px dashed #94a3b8; border-radius: 8px; padding: 18px; background-color: #f8fafc; height: 100%;">
            <div style="display: flex; justify-content: space-between; align-items: center;">
                <h3 style="margin: 0; color: #64748b;">🧬 Module 3: Early Multi-Disease Biomarker Screening</h3>
                <span style="background-color: #f1f5f9; color: #64748b; padding: 3px 10px; border-radius: 12px; font-weight: bold; font-size: 12px;">PLANNED</span>
            </div>
            <p style="color: #64748b; font-size: 14px; margin-top: 10px;">
                Multi-task deep representation learning for simultaneous early screening of metabolic syndrome, chronic kidney disease (CKD), and non-alcoholic fatty liver disease (NAFLD).
            </p>
            <p style="font-size: 12.5px; color: #94a3b8; margin: 0;"><em>Status: Future milestone. No synthetic data or stubbed models deployed.</em></p>
        </div>
        """,
        unsafe_allow_html=True
    )

with c4:
    st.markdown(
        """
        <div style="border: 1px dashed #94a3b8; border-radius: 8px; padding: 18px; background-color: #f8fafc; height: 100%;">
            <div style="display: flex; justify-content: space-between; align-items: center;">
                <h3 style="margin: 0; color: #64748b;">⏱️ Module 4: ICU Decompensation & Deterioration</h3>
                <span style="background-color: #f1f5f9; color: #64748b; padding: 3px 10px; border-radius: 12px; font-weight: bold; font-size: 12px;">PLANNED</span>
            </div>
            <p style="color: #64748b; font-size: 14px; margin-top: 10px;">
                Continuous temporal monitoring using bidirectional LSTM architectures on multi-variate ICU telemetry (MIMIC-IV) for early septic shock and acute respiratory failure prediction.
            </p>
            <p style="font-size: 12.5px; color: #94a3b8; margin: 0;"><em>Status: Future milestone. No synthetic data or stubbed models deployed.</em></p>
        </div>
        """,
        unsafe_allow_html=True
    )

st.markdown("---")

# Architectural Standards
st.subheader("Methodological & Ethical Principles")
f1, f2, f3, f4 = st.columns(4)

with f1:
    st.markdown("#### 🔒 Zero Label Leakage")
    st.caption("Strict separation between training and test sets prior to fitting imputers and standardizers. Implausible zeros treated as missing.")

with f2:
    st.markdown("#### 📐 Honest Calibration")
    st.caption("Brier scores and reliability diagrams reported alongside AUROC/AUPRC to prevent overconfident probability estimates.")

with f3:
    st.markdown("#### 🔍 Double-Audit XAI")
    st.caption("Exact mathematical feature attributions validated against independent LIME local perturbation surrogates.")

with f4:
    st.markdown("#### ⚖️ Generalization Audits")
    st.caption("Out-of-distribution performance drops measured via multi-site evaluations and demographic subgroup audits.")

st.sidebar.title("Navigation")
st.sidebar.info("Select a page above to evaluate patient risks, view benchmark curves, or explore model cards.")
st.sidebar.caption("HealthGuard AI v1.0.0")
