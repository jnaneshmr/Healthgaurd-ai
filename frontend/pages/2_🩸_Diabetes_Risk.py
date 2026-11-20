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

st.set_page_config(page_title="Diabetes Risk - HealthGuard AI", page_icon="🩸", layout="wide")

st.title("🩸 Type-2 Diabetes Risk Stratification")
st.markdown("Predictive assessment of 10-year type-2 diabetes risk using CDC BRFSS indicators with counterfactual XAI.")

render_disclaimer()

# Presets
st.markdown("### ⚡ Quick Presets")
preset_cols = st.columns(3)

AGE_LABELS = {
    1: "18–24", 2: "25–29", 3: "30–34", 4: "35–39", 5: "40–44",
    6: "45–49", 7: "50–54", 8: "55–59", 9: "60–64", 10: "65–69",
    11: "70–74", 12: "75–79", 13: "80+"
}

PRESETS_DIAB = {
    "Healthy Active Adult (Low Risk)": {
        "HighBP": 0, "HighChol": 0, "CholCheck": 1, "BMI": 22.8, "Smoker": 0,
        "Stroke": 0, "HeartDiseaseorAttack": 0, "PhysActivity": 1, "Fruits": 1,
        "Veggies": 1, "HvyAlcoholConsump": 0, "AnyHealthcare": 1, "NoDocbcCost": 0,
        "GenHlth": 1, "MentHlth": 0.0, "PhysHlth": 0.0, "DiffWalk": 0, "Sex": 0,
        "Age": 4, "Education": 6, "Income": 8
    },
    "High-Risk Metabolic Syndrome": {
        "HighBP": 1, "HighChol": 1, "CholCheck": 1, "BMI": 35.2, "Smoker": 1,
        "Stroke": 0, "HeartDiseaseorAttack": 1, "PhysActivity": 0, "Fruits": 0,
        "Veggies": 0, "HvyAlcoholConsump": 0, "AnyHealthcare": 1, "NoDocbcCost": 0,
        "GenHlth": 4, "MentHlth": 6.0, "PhysHlth": 12.0, "DiffWalk": 1, "Sex": 1,
        "Age": 10, "Education": 4, "Income": 4
    },
    "Sedentary Intermediate Risk": {
        "HighBP": 1, "HighChol": 0, "CholCheck": 1, "BMI": 28.5, "Smoker": 0,
        "Stroke": 0, "HeartDiseaseorAttack": 0, "PhysActivity": 0, "Fruits": 1,
        "Veggies": 1, "HvyAlcoholConsump": 0, "AnyHealthcare": 1, "NoDocbcCost": 0,
        "GenHlth": 3, "MentHlth": 2.0, "PhysHlth": 3.0, "DiffWalk": 0, "Sex": 1,
        "Age": 7, "Education": 5, "Income": 6
    }
}

if "diab_inputs" not in st.session_state:
    st.session_state["diab_inputs"] = PRESETS_DIAB["High-Risk Metabolic Syndrome"].copy()

with preset_cols[0]:
    if st.button("🟢 Load Healthy Active Adult", use_container_width=True):
        st.session_state["diab_inputs"] = PRESETS_DIAB["Healthy Active Adult (Low Risk)"].copy()
        st.rerun()

with preset_cols[1]:
    if st.button("🔴 Load Metabolic Syndrome Profile", use_container_width=True):
        st.session_state["diab_inputs"] = PRESETS_DIAB["High-Risk Metabolic Syndrome"].copy()
        st.rerun()

with preset_cols[2]:
    if st.button("🟠 Load Sedentary Profile", use_container_width=True):
        st.session_state["diab_inputs"] = PRESETS_DIAB["Sedentary Intermediate Risk"].copy()
        st.rerun()

cur_d = st.session_state["diab_inputs"]

# Input Form
st.markdown("### 📋 CDC BRFSS Health & Lifestyle Survey Indicators")

with st.form("diabetes_form"):
    c1, c2, c3 = st.columns(3)

    with c1:
        st.markdown("**Biometric & Health Indicators**")
        bmi = st.number_input("Body Mass Index (BMI, kg/m²)", min_value=10.0, max_value=70.0,
                              value=float(cur_d["BMI"]), step=0.1, help="Plausible range: 10.0 to 70.0")
        high_bp = st.selectbox("Diagnosed High Blood Pressure", options=[(0, "No (0)"), (1, "Yes (1)")],
                               index=int(cur_d["HighBP"]), format_func=lambda x: x[1])[0]
        high_chol = st.selectbox("Diagnosed High Cholesterol", options=[(0, "No (0)"), (1, "Yes (1)")],
                                index=int(cur_d["HighChol"]), format_func=lambda x: x[1])[0]
        chol_check = st.selectbox("Cholesterol Check in Past 5 Years", options=[(1, "Yes (1)"), (0, "No (0)")],
                                  index=0 if cur_d["CholCheck"] == 1 else 1, format_func=lambda x: x[1])[0]
        gen_hlth = st.selectbox("General Health Rating", options=[
            (1, "1 - Excellent"),
            (2, "2 - Very Good"),
            (3, "3 - Good"),
            (4, "4 - Fair"),
            (5, "5 - Poor")
        ], index=int(cur_d["GenHlth"]) - 1, format_func=lambda x: x[1])[0]

    with c2:
        st.markdown("**Lifestyle Behaviors & Morbidity**")
        smoker = st.selectbox("Smoked ≥100 Cigarettes in Lifetime", options=[(0, "No (0)"), (1, "Yes (1)")],
                              index=int(cur_d["Smoker"]), format_func=lambda x: x[1])[0]
        phys_activity = st.selectbox("Physical Activity (Past 30 Days)", options=[(1, "Yes (1)"), (0, "No (0)")],
                                     index=0 if cur_d["PhysActivity"] == 1 else 1, format_func=lambda x: x[1])[0]
        fruits = st.selectbox("Consume Fruit Daily", options=[(1, "Yes (1)"), (0, "No (0)")],
                              index=0 if cur_d["Fruits"] == 1 else 1, format_func=lambda x: x[1])[0]
        veggies = st.selectbox("Consume Vegetables Daily", options=[(1, "Yes (1)"), (0, "No (0)")],
                               index=0 if cur_d["Veggies"] == 1 else 1, format_func=lambda x: x[1])[0]
        hvy_alcohol = st.selectbox("Heavy Alcohol Consumption", options=[(0, "No (0)"), (1, "Yes (1)")],
                                   index=int(cur_d["HvyAlcoholConsump"]), format_func=lambda x: x[1])[0]
        diff_walk = st.selectbox("Difficulty Walking / Climbing Stairs", options=[(0, "No (0)"), (1, "Yes (1)")],
                                 index=int(cur_d["DiffWalk"]), format_func=lambda x: x[1])[0]

    with c3:
        st.markdown("**Demographics & Health History**")
        age_cat = st.selectbox("Age Bracket", options=list(AGE_LABELS.keys()),
                               index=int(cur_d["Age"]) - 1, format_func=lambda x: f"Category {x}: {AGE_LABELS[x]} yrs")
        sex_d = st.selectbox("Biological Sex", options=[(0, "Female (0)"), (1, "Male (1)")],
                             index=int(cur_d["Sex"]), format_func=lambda x: x[1])[0]
        stroke = st.selectbox("History of Stroke", options=[(0, "No (0)"), (1, "Yes (1)")],
                              index=int(cur_d["Stroke"]), format_func=lambda x: x[1])[0]
        heart_dis = st.selectbox("History of Heart Disease / Myocardial Infarction", options=[(0, "No (0)"), (1, "Yes (1)")],
                                 index=int(cur_d["HeartDiseaseorAttack"]), format_func=lambda x: x[1])[0]
        phys_hlth = st.slider("Days Physical Illness (Past 30 Days)", min_value=0.0, max_value=30.0, value=float(cur_d["PhysHlth"]))
        ment_hlth = st.slider("Days Mental Strain (Past 30 Days)", min_value=0.0, max_value=30.0, value=float(cur_d["MentHlth"]))
        any_healthcare = st.selectbox("Health Coverage / Insurance", options=[(1, "Yes (1)"), (0, "No (0)")],
                                      index=0 if cur_d["AnyHealthcare"] == 1 else 1, format_func=lambda x: x[1])[0]
        no_doc_cost = st.selectbox("Could Not See Doctor Due to Cost", options=[(0, "No (0)"), (1, "Yes (1)")],
                                   index=int(cur_d["NoDocbcCost"]), format_func=lambda x: x[1])[0]
        education = st.slider("Education Level (Scale 1–6)", min_value=1, max_value=6, value=int(cur_d["Education"]))
        income = st.slider("Household Income (Scale 1–8)", min_value=1, max_value=8, value=int(cur_d["Income"]))

    submit_diabetes = st.form_submit_button("🩸 Evaluate Diabetes Risk & Explain", use_container_width=True, type="primary")

if submit_diabetes:
    payload_d = {
        "HighBP": int(high_bp),
        "HighChol": int(high_chol),
        "CholCheck": int(chol_check),
        "BMI": float(bmi),
        "Smoker": int(smoker),
        "Stroke": int(stroke),
        "HeartDiseaseorAttack": int(heart_dis),
        "PhysActivity": int(phys_activity),
        "Fruits": int(fruits),
        "Veggies": int(veggies),
        "HvyAlcoholConsump": int(hvy_alcohol),
        "AnyHealthcare": int(any_healthcare),
        "NoDocbcCost": int(no_doc_cost),
        "GenHlth": int(gen_hlth),
        "MentHlth": float(ment_hlth),
        "PhysHlth": float(phys_hlth),
        "DiffWalk": int(diff_walk),
        "Sex": int(sex_d),
        "Age": int(age_cat),
        "Education": int(education),
        "Income": int(income)
    }

    st.session_state["diab_inputs"] = payload_d

    with st.spinner("Executing PyTorch neural network inference pipeline..."):
        try:
            pred_res_d = api_client.predict_diabetes(payload_d)
            explain_res_d = api_client.explain_diabetes(payload_d)

            st.markdown("---")
            st.subheader("Assessment Results")

            # 1. Gauge
            render_gauge(
                risk_score=pred_res_d["risk_score"],
                risk_label=pred_res_d["risk_label"],
                risk_percent=pred_res_d["risk_percent"]
            )

            st.markdown("---")
            st.subheader("🔍 Explainable AI: Marginal Feature Attributions & Counterfactuals")

            c_xai1, c_xai2 = st.columns([3, 2])

            with c_xai1:
                render_waterfall(
                    feature_contributions=explain_res_d["top_features"][:8],
                    title="Patient Feature Attributions (Marginal Risk Δ vs. Baseline)"
                )

            with c_xai2:
                render_lime_comparison(
                    shap_features=explain_res_d["top_features"],
                    module_name="diabetes"
                )

            # Detailed table of factors
            st.markdown("#### 📑 Comprehensive Factor Breakdown")
            df_table_d = pd.DataFrame(explain_res_d["top_features"])
            df_table_d.rename(columns={
                "feature": "Risk Indicator",
                "value": "Observed Value",
                "contribution": "Marginal Risk Δ",
                "direction": "Effect Direction",
                "clinical_meaning": "ADA Prediabetes Guideline Relevance"
            }, inplace=True)
            try:
                st.dataframe(df_table_d, use_container_width=True, hide_index=True)
            except Exception:
                st.markdown(df_table_d.to_html(index=False, classes="table"), unsafe_allow_html=True)

        except Exception as e:
            st.error(f"Prediction failed: {e}")
            st.caption("Ensure the FastAPI backend is running on http://127.0.0.1:8000")
