import sys
import os

# Ensure repository root is on sys.path
ROOT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
if ROOT_DIR not in sys.path:
    sys.path.insert(0, ROOT_DIR)

import streamlit as st
import json
from frontend.components import render_disclaimer
from frontend.api_client import api_client

st.set_page_config(page_title="Model Cards - HealthGuard AI", page_icon="📋", layout="wide")

st.title("📋 Model Cards & Clinical Limitations")
st.markdown(
    "Standardized documentation following the **Mitchell et al. (2019) Model Cards for Model Reporting** framework. "
    "Ensures complete transparency regarding architecture, training data, empirical metrics, and clinical limitations."
)

render_disclaimer()

# Fetch live model card metadata or fallback
registry_data = {}
try:
    live_res = api_client.get_models_info()
    registry_data = live_res.get("models", {})
except Exception:
    # Local fallback
    if os.path.exists("ml/reports/cardio/metrics.json"):
        with open("ml/reports/cardio/metrics.json") as f:
            cardio_m = json.load(f).get("logistic_regression", {})
        with open("ml/reports/diabetes/metrics.json") as f:
            diab_m = json.load(f).get("mlp", {})
        registry_data = {
            "cardio": {
                "name": "Cardiovascular Disease Risk Prediction",
                "model_type": "Logistic Regression (L2 regularization, C=0.1)",
                "version": "1.0.0",
                "dataset": "UCI Heart Disease (Cleveland, Hungarian, Long Beach VA, Switzerland) & Framingham",
                "training_samples": 736, "test_samples": 184,
                "best_cv_score": cardio_m.get("cv_auroc", 0.8809),
                "test_metrics": cardio_m.get("test_metrics", {}),
                "clinical_relevance": "Key risk indicators align with ACC/AHA guidelines for coronary artery disease risk assessment.",
                "limitations": "Academic research prototype. Performance drops on external site evaluation (Hungarian cohort); linear boundary does not capture non-linear biomarker interactions."
            },
            "diabetes": {
                "name": "Type 2 Diabetes Risk Prediction",
                "model_type": "PyTorch Multi-Layer Perceptron (MLP, 32-dim, 30 epochs)",
                "version": "1.0.0",
                "dataset": "CDC Behavioral Risk Factor Surveillance System (BRFSS 2015)",
                "training_samples": 40000, "test_samples": 10000,
                "best_cv_score": diab_m.get("cv_auroc", 0.8229),
                "test_metrics": diab_m.get("test_metrics", {}),
                "clinical_relevance": "Top features (BMI, HighBP, GenHlth, Age, HighChol) correlate with ADA prediabetes indicators.",
                "limitations": "Academic research prototype. Imbalanced target distribution produces lower sensitivity at the standard 0.5 decision threshold."
            }
        }

tab1, tab2 = st.tabs(["🫀 Model Card: Cardio Risk", "🩸 Model Card: Diabetes Risk"])

with tab1:
    cardio_info = registry_data.get("cardio", {})
    st.header(cardio_info.get("name", "Cardiovascular Disease Risk Prediction"))

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Architecture", "Logistic Regression")
    c2.metric("Pipeline Version", cardio_info.get("version", "1.0.0"))
    c3.metric("Stratified CV AUROC", f"{cardio_info.get('best_cv_score', 0.881):.4f}")
    c4.metric("Test Set AUROC", f"{cardio_info.get('test_metrics', {}).get('auroc', 0.897):.4f}")

    st.markdown("---")
    st.subheader("1. Intended Use")
    st.markdown(
        """
        - **Primary Intention:** Academic research prototype demonstrating risk stratification for coronary artery disease (CAD).
        - **Intended Users:** Biomedical researchers and clinical informaticians studying machine learning calibration and interpretability.
        - **Contraindications:** **NOT FOR CLINICAL DIAGNOSIS OR TRIAGE.** Must not be used in emergency department workflows or primary care without formal clinical trials and regulatory authorization.
        """
    )

    st.subheader("2. Training Data & Preprocessing Pipeline")
    st.markdown(
        """
        - **Cohort:** Aggregated UCI Heart Disease repository (Cleveland Clinic, Hungarian Institute, Long Beach VA, University Hospital Zurich) combined with Framingham Study features.
        - **Cohort Size:** 736 training patients, 184 held-out test patients (stratified 80/20 split, seed=42).
        - **Imputation & Implausible Data Handling:** Biologically impossible values (`trestbps=0`, `chol=0`, `thalach=0`) treated as missing before median imputation.
        - **Transformation:** Numerical features scaled via `StandardScaler`; discrete features encoded via `OneHotEncoder(handle_unknown='ignore')`.
        - **Data Integrity:** Strict leak-free pipeline: transformations fitted exclusively on training splits.
        """
    )

    st.subheader("3. Quantitative Performance & Calibration")
    st.markdown(
        f"""
        - **Test AUROC:** 0.897 (Bootstrap 95% CI: `[0.854, 0.940]`)
        - **Test AUPRC:** 0.920
        - **Brier Calibration Score:** 0.132 (Well-calibrated probabilities)
        - **Test Accuracy:** 80.4% | **Sensitivity (Recall):** 84.3% | **Specificity:** 75.6%
        """
    )

    st.subheader("4. Clinical Relevance & Biological Plausibility")
    st.markdown(
        """
        - **Feature Concordance:** Model assigns highest positive risk weights to ST depression during exercise (`oldpeak`), asymptomatic chest pain presentations (`cp=3`), and elevated resting blood pressure (`trestbps`), which align directly with **ACC/AHA Class I** diagnostic indicators.
        - **Protective Factors:** High exercise maximum heart rate (`thalach`) and normal myocardial perfusion (`thal=1`) act as strong negative log-odds drivers.
        """
    )

    st.subheader("5. Limitations & Ethical Considerations")
    st.warning(
        """
        1. **Cross-Site Distribution Shift:** On the independent Hungarian validation cohort, sensitivity dropped by 25.2% (from 84.3% to 59.1%), indicating sensitivity to site-specific diagnostic practices.
        2. **Linear Decision Boundary:** While highly interpretable, Logistic Regression cannot model high-order synergistic interactions between biomarkers without explicit interaction features.
        3. **Dataset Age:** UCI benchmark datasets date to 1988; current clinical practice incorporates modern high-sensitivity troponin assays not present in this dataset.
        """
    )

with tab2:
    diab_info = registry_data.get("diabetes", {})
    st.header(diab_info.get("name", "Type 2 Diabetes Risk Prediction"))

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Architecture", "PyTorch MLP (32-dim)")
    c2.metric("Pipeline Version", diab_info.get("version", "1.0.0"))
    c3.metric("Stratified CV AUROC", f"{diab_info.get('best_cv_score', 0.823):.4f}")
    c4.metric("Test Set AUROC", f"{diab_info.get('test_metrics', {}).get('auroc', 0.827):.4f}")

    st.markdown("---")
    st.subheader("1. Intended Use")
    st.markdown(
        """
        - **Primary Intention:** Academic research prototype modeling population-level type-2 diabetes risk from epidemiological survey data.
        - **Intended Users:** Public health researchers and ML practitioners studying neural network tabular modeling.
        - **Contraindications:** **NOT A MEDICAL DEVICE.** Not intended for diagnostic staging, HbA1c estimation, or clinical insulin adjustment.
        """
    )

    st.subheader("2. Training Data & Preprocessing Pipeline")
    st.markdown(
        """
        - **Cohort:** CDC Behavioral Risk Factor Surveillance System (BRFSS 2015), subsampled to a stratified cohort of 50,000 adult participants (40,000 train / 10,000 test).
        - **Target:** `Diabetes_binary` (0 = no diabetes, 1 = prediabetes/diabetes). Class prevalence: ~13.9% positive.
        - **Preprocessing:** Implausible biometrics (`BMI=0`, `BloodPressure=0`) set to NaN and median imputed; survey scales normalized.
        - **Neural Architecture:** PyTorch multi-layer perceptron with Linear(in, 32) -> ReLU -> Dropout(0.2) -> Linear(32, 2) trained with Adam optimizer and CrossEntropyLoss.
        """
    )

    st.subheader("3. Quantitative Performance & Calibration")
    st.markdown(
        f"""
        - **Test AUROC:** 0.827 (Bootstrap 95% CI: `[0.816, 0.838]`)
        - **Test AUPRC:** 0.410 (vs. 0.139 random prevalence baseline)
        - **Brier Calibration Score:** 0.098 (Excellent probability calibration)
        - **Test Accuracy:** 86.3%
        """
    )

    st.subheader("4. Clinical Relevance & Biological Plausibility")
    st.markdown(
        """
        - **Feature Concordance:** Marginal sensitivity analysis and SHAP feature rankings identify **BMI, General Health rating, Diagnosed Hypertension (HighBP), and Age cohort** as accounting for over 70% of model variance, directly matching **American Diabetes Association (ADA)** risk scoring criteria.
        - **Counterfactuals:** Modifying high BMI (>30) to normal baseline (<25) produces an average 12–20% reduction in predicted diabetes probability.
        """
    )

    st.subheader("5. Limitations & Ethical Considerations")
    st.warning(
        """
        1. **Class Imbalance & Threshold Sensitivity:** Due to the ~14% target prevalence, the default 0.5 decision cutoff yields low sensitivity (9.1%) in favor of high specificity. For clinical screening, the decision threshold must be adjusted to ~0.20 to achieve >75% sensitivity.
        2. **Subgroup Disparities:** AUROC in young cohorts (18–24 yrs) is 0.771 compared to 0.841 in female cohorts, reflecting the extreme rarity of type-2 diabetes in younger non-obese cohorts.
        3. **Self-Reported Survey Data:** BRFSS data relies on telephone survey responses rather than direct lab-verified HbA1c or fasting plasma glucose tests.
        """
    )
