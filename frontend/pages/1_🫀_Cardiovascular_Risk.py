import sys
import os

# Ensure repository root is on sys.path
ROOT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
if ROOT_DIR not in sys.path:
    sys.path.insert(0, ROOT_DIR)

import streamlit as st
import pandas as pd
from frontend.components import render_disclaimer, render_gauge, render_waterfall, render_lime_comparison
from frontend.api_client import api_client

st.set_page_config(page_title="Cardiovascular Risk - HealthGuard AI", page_icon="🫀", layout="wide")

st.title("🫀 Cardiovascular Risk Stratification")
st.markdown("Predictive assessment of coronary artery disease risk with exact log-odds feature attributions.")

render_disclaimer()

# Presets
st.markdown("### ⚡ Quick Presets")
preset_cols = st.columns(3)

PRESETS = {
    "Healthy Adult (Low Risk)": {
        "age": 36.0, "sex": 0, "cp": 0, "trestbps": 115.0, "chol": 175.0,
        "fbs": 0, "restecg": 0, "thalach": 175.0, "exang": 0,
        "oldpeak": 0.0, "slope": 0, "ca": 0, "thal": 1
    },
    "High-Risk Cardiac Patient (Symptomatic)": {
        "age": 64.0, "sex": 1, "cp": 3, "trestbps": 160.0, "chol": 280.0,
        "fbs": 1, "restecg": 1, "thalach": 115.0, "exang": 1,
        "oldpeak": 2.6, "slope": 2, "ca": 2, "thal": 3
    },
    "Borderline Intermediate Risk": {
        "age": 52.0, "sex": 1, "cp": 2, "trestbps": 138.0, "chol": 235.0,
        "fbs": 0, "restecg": 1, "thalach": 142.0, "exang": 0,
        "oldpeak": 1.1, "slope": 1, "ca": 1, "thal": 2
    }
}

if "cardio_inputs" not in st.session_state:
    st.session_state["cardio_inputs"] = PRESETS["High-Risk Cardiac Patient (Symptomatic)"].copy()

with preset_cols[0]:
    if st.button("🟢 Load Healthy Adult", use_container_width=True):
        st.session_state["cardio_inputs"] = PRESETS["Healthy Adult (Low Risk)"].copy()
        st.rerun()

with preset_cols[1]:
    if st.button("🔴 Load High-Risk Cardiac", use_container_width=True):
        st.session_state["cardio_inputs"] = PRESETS["High-Risk Cardiac Patient (Symptomatic)"].copy()
        st.rerun()

with preset_cols[2]:
    if st.button("🟠 Load Borderline Patient", use_container_width=True):
        st.session_state["cardio_inputs"] = PRESETS["Borderline Intermediate Risk"].copy()
        st.rerun()

cur = st.session_state["cardio_inputs"]

# Input Form
st.markdown("### 📋 Clinical Biomarkers & Diagnostic Inputs")

with st.form("cardio_form"):
    col1, col2, col3 = st.columns(3)

    with col1:
        st.markdown("**Demographics & Vitals**")
        age = st.number_input("Age (years)", min_value=18.0, max_value=120.0, value=float(cur["age"]), step=1.0)
        sex = st.selectbox("Biological Sex", options=[(1, "Male (1)"), (0, "Female (0)")],
                           index=0 if cur["sex"] == 1 else 1, format_func=lambda x: x[1])[0]
        trestbps = st.number_input("Resting Blood Pressure (mm Hg)", min_value=50.0, max_value=250.0, value=float(cur["trestbps"]), step=1.0,
                                   help="Systolic blood pressure on hospital admission.")
        chol = st.number_input("Serum Cholesterol (mg/dL)", min_value=50.0, max_value=600.0, value=float(cur["chol"]), step=1.0,
                               help="Total serum cholesterol.")

    with col2:
        st.markdown("**Symptoms & Stress Testing**")
        cp = st.selectbox("Chest Pain Type", options=[
            (0, "Typical Angina (0)"),
            (1, "Atypical Angina (1)"),
            (2, "Non-Anginal Pain (2)"),
            (3, "Asymptomatic (3)")
        ], index=int(cur["cp"]), format_func=lambda x: x[1])[0]
        thalach = st.number_input("Max Heart Rate Achieved (bpm)", min_value=50.0, max_value=230.0, value=float(cur["thalach"]), step=1.0,
                                  help="Peak heart rate recorded during exercise treadmill test.")
        exang = st.selectbox("Exercise-Induced Angina", options=[(0, "No (0)"), (1, "Yes (1)")],
                             index=int(cur["exang"]), format_func=lambda x: x[1])[0]
        fbs = st.selectbox("Fasting Blood Sugar > 120 mg/dL", options=[(0, "False / Normal (0)"), (1, "True / Elevated (1)")],
                           index=int(cur["fbs"]), format_func=lambda x: x[1])[0]

    with col3:
        st.markdown("**ECG & Cardiac Imaging**")
        oldpeak = st.number_input("ST Depression (oldpeak, mm)", min_value=0.0, max_value=10.0, value=float(cur["oldpeak"]), step=0.1,
                                  help="ST depression induced by exercise relative to rest.")
        slope = st.selectbox("ST Segment Slope", options=[
            (0, "Upsloping (0)"),
            (1, "Flat (1)"),
            (2, "Downsloping (2)")
        ], index=min(int(cur["slope"]), 2), format_func=lambda x: x[1])[0]
        restecg = st.selectbox("Resting ECG", options=[
            (0, "Normal (0)"),
            (1, "ST-T Wave Abnormality (1)"),
            (2, "Left Ventricular Hypertrophy (2)")
        ], index=int(cur["restecg"]), format_func=lambda x: x[1])[0]
        ca = st.slider("Major Vessels Colored by Fluoroscopy (ca)", min_value=0, max_value=3, value=min(int(cur["ca"]), 3))
        thal = st.selectbox("Thalassemia Defect (thal)", options=[
            (1, "Normal (1)"),
            (2, "Fixed Defect (2)"),
            (3, "Reversible Defect (3)")
        ], index=min(max(int(cur["thal"]) - 1, 0), 2), format_func=lambda x: x[1])[0]

    submit_cardio = st.form_submit_button("🫀 Evaluate Cardiovascular Risk & Explain", use_container_width=True, type="primary")

if submit_cardio:
    payload = {
        "age": float(age),
        "sex": int(sex),
        "cp": int(cp),
        "trestbps": float(trestbps),
        "chol": float(chol),
        "fbs": int(fbs),
        "restecg": int(restecg),
        "thalach": float(thalach),
        "exang": int(exang),
        "oldpeak": float(oldpeak),
        "slope": int(slope),
        "ca": int(ca),
        "thal": int(thal)
    }

    st.session_state["cardio_inputs"] = payload

    with st.spinner("Executing calibrated inference pipeline..."):
        try:
            pred_res = api_client.predict_cardio(payload)
            explain_res = api_client.explain_cardio(payload)

            st.markdown("---")
            st.subheader("Assessment Results")

            # 1. Gauge
            render_gauge(
                risk_score=pred_res["risk_score"],
                risk_label=pred_res["risk_label"],
                risk_percent=pred_res["risk_percent"]
            )

            st.markdown("---")
            st.subheader("🔍 Explainable AI: Feature Attributions & Risk Drivers")

            col_xai1, col_xai2 = st.columns([3, 2])

            with col_xai1:
                render_waterfall(
                    feature_contributions=explain_res["top_features"][:8],
                    title="Patient Feature Attributions (Log-Odds Impact)"
                )

            with col_xai2:
                render_lime_comparison(
                    shap_features=explain_res["top_features"],
                    module_name="cardio"
                )

            # Detailed table of factors
            st.markdown("#### 📑 Comprehensive Factor Breakdown")
            df_table = pd.DataFrame(explain_res["top_features"])
            df_table.rename(columns={
                "feature": "Biomarker",
                "value": "Observed Value",
                "contribution": "Log-Odds Impact",
                "direction": "Effect Direction",
                "clinical_meaning": "ACC / AHA Clinical Guideline Relevance"
            }, inplace=True)
            try:
                st.dataframe(df_table, use_container_width=True, hide_index=True)
            except Exception:
                st.markdown(df_table.to_html(index=False, classes="table"), unsafe_allow_html=True)

        except Exception as e:
            st.error(f"Prediction failed: {e}")
            st.caption("Ensure the FastAPI backend is running on http://127.0.0.1:8000")
