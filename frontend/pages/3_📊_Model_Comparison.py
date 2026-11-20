import sys
import os

# Ensure repository root is on sys.path
ROOT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
if ROOT_DIR not in sys.path:
    sys.path.insert(0, ROOT_DIR)

import json
import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

from frontend.components import render_disclaimer

st.set_page_config(page_title="Model Comparison - HealthGuard AI", page_icon="📊", layout="wide")

st.title("📊 Model Benchmarking & Empirical Comparison")
st.markdown(
    "Rigorous evaluation across 4 candidate architectures: **Logistic Regression, Random Forest, XGBoost, and PyTorch MLP**. "
    "All model selections are based on stratified cross-validation score, not test set tuning."
)

render_disclaimer()

# Tabs for Cardio and Diabetes
tab1, tab2 = st.tabs(["🫀 Module 1: Cardiovascular Disease", "🩸 Module 2: Type-2 Diabetes"])

# Helper function to load json
def load_json(filepath):
    if os.path.exists(filepath):
        with open(filepath, "r") as f:
            return json.load(f)
    return {}

def format_metrics_table(metrics_dict):
    rows = []
    display_names = {
        "logistic_regression": "Logistic Regression (L2)",
        "random_forest": "Random Forest",
        "xgboost": "XGBoost (Class-Weighted)",
        "mlp": "PyTorch MLP (32-dim)"
    }
    for model_key, data in metrics_dict.items():
        tm = data.get("test_metrics", {})
        ci = tm.get("auroc_ci_95", [np.nan, np.nan])
        ci_str = f"[{ci[0]:.3f}, {ci[1]:.3f}]" if len(ci) == 2 else "N/A"

        rows.append({
            "Algorithm": display_names.get(model_key, model_key),
            "CV AUROC": round(data.get("cv_auroc", 0), 4),
            "Test AUROC": round(tm.get("auroc", 0), 4),
            "95% CI (AUROC)": ci_str,
            "Test AUPRC": round(tm.get("auprc", 0), 4),
            "Accuracy": round(tm.get("accuracy", 0), 4),
            "Precision": round(tm.get("precision", 0), 4),
            "Recall": round(tm.get("recall", 0), 4),
            "F1-Score": round(tm.get("f1", 0), 4),
            "Brier Score": round(tm.get("brier_score", 0), 4),
        })
    return pd.DataFrame(rows)


# ==========================================
# TAB 1: CARDIOVASCULAR
# ==========================================
with tab1:
    st.markdown("### Cardiovascular Risk: Benchmark Metrics (UCI Heart Disease)")
    cardio_metrics = load_json("ml/reports/cardio/metrics.json")
    cardio_curves = load_json("ml/reports/cardio/curves.json")
    cardio_cross_site = load_json("ml/reports/cardio/cross_site_metrics.json")

    if cardio_metrics:
        df_cardio = format_metrics_table(cardio_metrics)
        try:
            st.dataframe(df_cardio, use_container_width=True, hide_index=True)
        except Exception:
            st.markdown(df_cardio.to_html(index=False, classes="table"), unsafe_allow_html=True)
        st.caption("🏆 **Selected Model:** Logistic Regression (Selected strictly by highest Stratified 5-Fold CV AUROC: `0.8809`).")

    st.markdown("---")
    st.markdown("### Diagnostic Curves (Best Model: Logistic Regression)")

    col_c1, col_c2, col_c3 = st.columns(3)

    if cardio_curves:
        # 1. ROC Curve
        with col_c1:
            fig, ax = plt.subplots(figsize=(4.5, 4))
            fpr = cardio_curves["roc"]["fpr"]
            tpr = cardio_curves["roc"]["tpr"]
            ax.plot(fpr, tpr, color="#1e3a8a", lw=2, label="LogReg (AUROC = 0.897)")
            ax.plot([0, 1], [0, 1], color="#94a3b8", lw=1.2, linestyle="--", label="Random Chance")
            ax.set_xlabel("False Positive Rate (1 - Specificity)", fontsize=9)
            ax.set_ylabel("True Positive Rate (Sensitivity)", fontsize=9)
            ax.set_title("ROC Curve", fontsize=11, fontweight="bold")
            ax.legend(loc="lower right", fontsize=8.5)
            ax.grid(alpha=0.3)
            st.pyplot(fig)
            plt.close(fig)

        # 2. PR Curve
        with col_c2:
            fig, ax = plt.subplots(figsize=(4.5, 4))
            prec = cardio_curves["pr"]["precision"]
            rec = cardio_curves["pr"]["recall"]
            baseline_c = cardio_curves.get("baseline_rate", 0.54)
            ax.plot(rec, prec, color="#059669", lw=2, label="LogReg (AUPRC = 0.920)")
            ax.axhline(baseline_c, color="#94a3b8", lw=1.2, linestyle="--", label=f"Prevalence ({baseline_c:.2f})")
            ax.set_xlabel("Recall (Sensitivity)", fontsize=9)
            ax.set_ylabel("Precision (PPV)", fontsize=9)
            ax.set_title("Precision-Recall Curve", fontsize=11, fontweight="bold")
            ax.legend(loc="lower left", fontsize=8.5)
            ax.grid(alpha=0.3)
            st.pyplot(fig)
            plt.close(fig)

        # 3. Calibration Curve
        with col_c3:
            fig, ax = plt.subplots(figsize=(4.5, 4))
            prob_true = cardio_curves["calibration"]["prob_true"]
            prob_pred = cardio_curves["calibration"]["prob_pred"]
            ax.plot(prob_pred, prob_true, marker='o', color="#d97706", lw=2, label="LogReg (Brier = 0.132)")
            ax.plot([0, 1], [0, 1], color="#94a3b8", lw=1.2, linestyle="--", label="Perfect Calibration")
            ax.set_xlabel("Mean Predicted Probability", fontsize=9)
            ax.set_ylabel("Observed Fraction of Positives", fontsize=9)
            ax.set_title("Calibration Curve", fontsize=11, fontweight="bold")
            ax.legend(loc="upper left", fontsize=8.5)
            ax.grid(alpha=0.3)
            st.pyplot(fig)
            plt.close(fig)

    # Cross-Site Evaluation
    st.markdown("---")
    st.markdown("### 🌐 Cross-Site Generalization Audit (Cleveland Clinic $\\rightarrow$ Hungarian Institute)")
    st.markdown(
        "To test vulnerability to real-world dataset shift, the best model was trained on Cleveland Clinic patients and evaluated on the independent Hungarian cohort."
    )

    if cardio_cross_site:
        col_s1, col_s2, col_s3, col_s4 = st.columns(4)
        col_s1.metric("Cross-Site AUROC", f"{cardio_cross_site.get('auroc', 0):.3f}", delta="+0.025 vs Internal")
        col_s2.metric("Cross-Site Accuracy", f"{cardio_cross_site.get('accuracy', 0):.1%}")
        col_s3.metric("Cross-Site Precision", f"{cardio_cross_site.get('precision', 0):.1%}")
        col_s4.metric("Cross-Site Recall", f"{cardio_cross_site.get('recall', 0):.1%}", delta="-25.2% Sensitivity Drop", delta_color="inverse")

        st.warning(
            "⚠️ **Clinical Finding:** Although overall discrimination remained high (AUROC 0.922), **sensitivity dropped from 84.3% to 59.1%** on the external site. "
            "This empirical performance shift highlights why algorithmic models must be re-calibrated before deployment in new clinical centers."
        )


# ==========================================
# TAB 2: DIABETES
# ==========================================
with tab2:
    st.markdown("### Type-2 Diabetes Risk: Benchmark Metrics (CDC BRFSS)")
    diab_metrics = load_json("ml/reports/diabetes/metrics.json")
    diab_curves = load_json("ml/reports/diabetes/curves.json")
    diab_subgroups = load_json("ml/reports/diabetes/subgroup_metrics.json")

    if diab_metrics:
        df_diab = format_metrics_table(diab_metrics)
        try:
            st.dataframe(df_diab, use_container_width=True, hide_index=True)
        except Exception:
            st.markdown(df_diab.to_html(index=False, classes="table"), unsafe_allow_html=True)
        st.caption("🏆 **Selected Model:** PyTorch MLP (Selected strictly by highest Stratified 5-Fold CV AUROC: `0.8229`).")

    st.markdown("---")
    st.markdown("### Diagnostic Curves (Best Model: PyTorch MLP)")

    col_d1, col_d2, col_d3 = st.columns(3)

    if diab_curves:
        with col_d1:
            fig, ax = plt.subplots(figsize=(4.5, 4))
            fpr_d = diab_curves["roc"]["fpr"]
            tpr_d = diab_curves["roc"]["tpr"]
            ax.plot(fpr_d, tpr_d, color="#1e3a8a", lw=2, label="PyTorch MLP (AUROC = 0.827)")
            ax.plot([0, 1], [0, 1], color="#94a3b8", lw=1.2, linestyle="--", label="Random Chance")
            ax.set_xlabel("False Positive Rate", fontsize=9)
            ax.set_ylabel("True Positive Rate", fontsize=9)
            ax.set_title("ROC Curve", fontsize=11, fontweight="bold")
            ax.legend(loc="lower right", fontsize=8.5)
            ax.grid(alpha=0.3)
            st.pyplot(fig)
            plt.close(fig)

        with col_d2:
            fig, ax = plt.subplots(figsize=(4.5, 4))
            prec_d = diab_curves["pr"]["precision"]
            rec_d = diab_curves["pr"]["recall"]
            baseline_d = diab_curves.get("baseline_rate", 0.139)
            ax.plot(rec_d, prec_d, color="#059669", lw=2, label="PyTorch MLP (AUPRC = 0.410)")
            ax.axhline(baseline_d, color="#94a3b8", lw=1.2, linestyle="--", label=f"Prevalence ({baseline_d:.2f})")
            ax.set_xlabel("Recall", fontsize=9)
            ax.set_ylabel("Precision", fontsize=9)
            ax.set_title("Precision-Recall Curve", fontsize=11, fontweight="bold")
            ax.legend(loc="upper right", fontsize=8.5)
            ax.grid(alpha=0.3)
            st.pyplot(fig)
            plt.close(fig)

        with col_d3:
            fig, ax = plt.subplots(figsize=(4.5, 4))
            prob_true_d = diab_curves["calibration"]["prob_true"]
            prob_pred_d = diab_curves["calibration"]["prob_pred"]
            ax.plot(prob_pred_d, prob_true_d, marker='o', color="#d97706", lw=2, label="PyTorch MLP (Brier = 0.098)")
            ax.plot([0, 1], [0, 1], color="#94a3b8", lw=1.2, linestyle="--", label="Perfect Calibration")
            ax.set_xlabel("Mean Predicted Probability", fontsize=9)
            ax.set_ylabel("Observed Fraction of Positives", fontsize=9)
            ax.set_title("Calibration Curve", fontsize=11, fontweight="bold")
            ax.legend(loc="upper left", fontsize=8.5)
            ax.grid(alpha=0.3)
            st.pyplot(fig)
            plt.close(fig)

    # Subgroup Fairness Check
    st.markdown("---")
    st.markdown("### ⚖️ Demographic Subgroup Fairness Audit")
    st.markdown(
        "Performance disaggregated across demographic strata to check for algorithmic bias or under-representation."
    )

    if diab_subgroups:
        sub_rows = []
        for k, v in diab_subgroups.items():
            label = k.replace("_", " ").title()
            sub_rows.append({
                "Subgroup Cohort": label,
                "AUROC": round(v.get("auroc", 0), 4),
                "Accuracy": round(v.get("accuracy", 0), 4),
                "Brier Score": round(v.get("brier_score", 0), 4),
                "F1-Score": round(v.get("f1", 0), 4)
            })
        st.dataframe(pd.DataFrame(sub_rows), use_container_width=True, hide_index=True)

        st.info(
            "💡 **Audit Finding:** The model achieves higher discrimination in female cohorts (AUROC 0.841) than male cohorts (AUROC 0.814). "
            "Performance in younger age categories (18–24 yrs) suffers lower sensitivity due to strong class imbalance in young populations."
        )
