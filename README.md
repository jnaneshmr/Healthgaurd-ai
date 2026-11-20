# 🏥 HealthGuard AI: Intelligent Predictive Healthcare Analytics

> **⚠️ MANDATORY MEDICAL RESEARCH DISCLAIMER**  
> **Research prototype. Not a medical device. Not for clinical use.**  
> HealthGuard AI is an academic clinical analytics and machine learning prototype. Outputs must never replace qualified clinical judgment, direct physician evaluation, diagnostic imaging, or standard clinical triage protocols.

---

## 📌 Executive Summary

**HealthGuard AI** is an end-to-end clinical decision-support and predictive analytics platform engineered to stratify patient risks for cardiovascular and metabolic diseases. The platform adheres strictly to non-negotiable healthcare ML rules: zero label leakage, stratified train/test partitioning prior to preprocessor fitting, honest probability calibration (Brier scores & reliability diagrams), bootstrap 95% confidence intervals, external site generalizability checks, and dual-layer Explainable AI (SHAP and LIME).

```mermaid
flowchart TD
    subgraph Data_Layer["1. Data Ingestion & Leak-Free Preprocessing"]
        A1["UCI Heart Disease (4 Sites) & Framingham"] --> B1["Implausible Zero Imputer (e.g., BP=0 -> NaN)"]
        A2["CDC BRFSS Survey (50,000 Cohort)"] --> B2["Median Imputation + Scaling & One-Hot"]
        B1 --> C1["Stratified 80/20 Partition (Seed 42)"]
        B2 --> C2["Stratified 80/20 Partition (Seed 42)"]
    end

    subgraph Modeling_Layer["2. Model Benchmarking & CV Selection"]
        C1 --> M1["Candidate Benchmark:<br/>LogReg, RF, XGBoost, PyTorch MLP"]
        C2 --> M2["Candidate Benchmark:<br/>LogReg, RF, XGBoost, PyTorch MLP"]
        M1 --> D1["Best Cardio Model:<br/>Calibrated Logistic Regression (CV: 0.8809)"]
        M2 --> D2["Best Diabetes Model:<br/>PyTorch MLP 32-dim (CV: 0.8229)"]
    end

    subgraph XAI_Layer["3. Dual-Audit Explainability (XAI)"]
        D1 --> X1["Exact Log-Odds Decomp ($w_i \cdot z_i$)<br/>+ LIME Local Surrogate (80% Top-5 Overlap)"]
        D2 --> X2["Counterfactual Marginal Sensitivity ($\Delta P$)<br/>+ LIME Local Surrogate (80% Top-5 Overlap)"]
    end

    subgraph Service_Layer["4. Production Serving & Persistence"]
        D1 & X1 --> S1["FastAPI REST Backend (:8000)<br/>Pydantic Clinical Range Validations"]
        D2 & X2 --> S1
        S1 --> DB["SQLite Prediction Audit Log<br/>(prediction_log.db via SQLAlchemy)"]
        S1 --> UI["Streamlit Clinical Dashboard (:8501)<br/>(Interactive Gauges, Waterfalls, Cards)"]
    end
```

---

## 🗂️ Modules & Scope

| Module | Condition / Domain | Dataset | Status | Selected Architecture | Test AUROC [95% CI] |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Module 1** | **Cardiovascular Disease Risk** | UCI Heart Disease & Framingham | **Active / Implemented** | Calibrated Logistic Regression (L2) | **0.8972** [0.8539 – 0.9404] |
| **Module 2** | **Type-2 Diabetes Risk** | CDC BRFSS (50,000 Cohort) | **Active / Implemented** | PyTorch MLP (32-dim) | **0.8271** [0.8164 – 0.8375] |
| **Module 3** | **Multi-Disease Screening** | Planned (UK Biobank Multi-Omics) | **Planned / Future Work** | Multi-Task Latent Representations | *Protocol Design Stage* |
| **Module 4** | **ICU Decompensation (LSTM)** | Planned (MIMIC-IV Telemetry) | **Planned / Future Work** | Temporal BiLSTM / GRU | *Protocol Design Stage* |

---

## 📊 Empirical Benchmarks & Results

### Module 1: Cardiovascular Disease (Held-out Test Cohort, N=184)
Selected model chosen strictly by **highest Stratified 5-Fold Cross-Validation AUROC**, not test set tuning.

| Algorithm | CV AUROC | Test AUROC | 95% CI (AUROC) | Test AUPRC | Accuracy | Precision | Recall | F1-Score | Brier Score |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Logistic Regression (L2)** 🏆 | **0.8809** | **0.8972** | **[0.8539, 0.9404]** | **0.9203** | **80.43%** | **81.13%** | **84.31%** | **0.8269** | **0.1316** |
| Random Forest | 0.8750 | 0.9038 | [0.8555, 0.9439] | 0.9204 | 79.89% | 79.82% | 85.29% | 0.8246 | 0.1240 |
| XGBoost | 0.8536 | 0.8757 | [0.8185, 0.9249] | 0.8811 | 82.07% | 82.24% | 86.27% | 0.8421 | 0.1344 |
| PyTorch MLP | 0.8779 | 0.8981 | [0.8514, 0.9418] | 0.9058 | 82.07% | 81.65% | 87.25% | 0.8436 | 0.1275 |

- **External Site Generalizability Check:** Model trained exclusively on the Cleveland Clinic cohort and evaluated on the independent Hungarian Institute cohort. While overall discrimination held strong (AUROC 0.9221, Accuracy 84.38%), **sensitivity dropped from 84.31% to 59.09%**. This proves empirical distribution shift across clinical sites and reinforces the need for local site recalibration.

---

### Module 2: Type-2 Diabetes Risk (Held-out Test Cohort, N=10,000)

| Algorithm | CV AUROC | Test AUROC | 95% CI (AUROC) | Test AUPRC | Accuracy | Precision | Recall | F1-Score | Brier Score |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **PyTorch MLP (32-dim)** 🏆 | **0.8229** | **0.8271** | **[0.8164, 0.8375]** | **0.4099** | **86.34%** | **55.95%** | **9.12%** | **0.1568** | **0.0985** |
| Logistic Regression | 0.8184 | 0.8248 | [0.8141, 0.8350] | 0.3990 | 86.20% | 51.72% | 14.00% | 0.2203 | 0.0990 |
| Random Forest | 0.8011 | 0.8093 | [0.7978, 0.8202] | 0.3811 | 85.93% | 48.16% | 13.14% | 0.2064 | 0.1011 |
| XGBoost | 0.8160 | 0.8187 | [0.8079, 0.8291] | 0.3909 | 72.80% | 31.04% | 77.96% | 0.4440 | 0.1732 |

- **Demographic Subgroup Fairness Audit:**
  - *Sex Strata:* Female AUROC: `0.8332` | Male AUROC: `0.8192`
  - *Age Strata:* Age 18–24 AUROC: `0.5806` (extreme rarity of positive diabetes cases: 4/215) | Age 50–54 AUROC: `0.8323` | Age 80+ AUROC: `0.7134`

---

## 🔍 Explainable AI (XAI) Architecture

1. **Cardiovascular Module:** Exact mathematical log-odds feature attribution ($w_i \cdot z_i$) decomposed from the fitted `ColumnTransformer` (standardized numerical features + one-hot encoded discrete categories) and model coefficients. Benchmarked against LIME local surrogates (80% top-5 rank overlap).
2. **Diabetes Module:** Marginal counterfactual sensitivity analysis evaluating individual risk shifts ($\Delta P$) when single features are ablated against a healthy population baseline profile.

---

## 🛠️ Step-by-Step Execution Guide

### Prerequisites
- Python 3.10+ (tested on Python 3.12.9)
- Packages pinned in `requirements.txt`

### 1. Environment Setup
```powershell
# Clone or navigate to the repository
cd C:\Users\DELL\healthguard-ai

# Optional: Add Python & Scripts to current PowerShell session
$env:Path = "C:\Users\DELL\AppData\Local\Programs\Python\Python312;C:\Users\DELL\AppData\Local\Programs\Python\Python312\Scripts;" + $env:Path
```

### 2. How to Run Each Stage Individually

#### Stage A: Data Ingestion & Preparation
Downloads datasets and performs leak-free preprocessing:
```powershell
python -m scripts.download_data
python -m ml.cardio.prepare_data
python -m ml.diabetes.prepare_data
```

#### Stage B: Model Training & Cross-Validation
Trains all 4 model families per module, selects the best model by CV score, and saves `.joblib` pipelines:
```powershell
python -m ml.cardio.train
python -m ml.diabetes.train
```

#### Stage C: Diagnostic Curve & Explainability Generation
Precomputes ROC, PR, and Calibration curves for the dashboard:
```powershell
python -m scripts.generate_curves
```

#### Stage D: Full Test Suite Verification (35 Tests)
Runs API validation tests, clinical boundary checks, pipeline sanity, and data leakage audits:
```powershell
python -m pytest -v
```

#### Stage E: Start the FastAPI Backend
```powershell
python -m uvicorn backend.app.main:app --reload --host 127.0.0.1 --port 8000
```
- **Interactive OpenAPI Documentation:** [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs)
- **Health Check Endpoint:** [http://127.0.0.1:8000/health](http://127.0.0.1:8000/health)
- **Model Registry & Governance:** [http://127.0.0.1:8000/models](http://127.0.0.1:8000/models)

#### Stage F: Launch the Streamlit Clinical Dashboard
In a second terminal:
```powershell
streamlit run frontend/streamlit_app.py
```
- **Interactive Web App:** [http://localhost:8501](http://localhost:8501)

### 3. Automated One-Command Script (`scripts/run_all.sh`)
On Linux/macOS or Git Bash for Windows:
```bash
chmod +x scripts/run_all.sh
./scripts/run_all.sh
```

---

## ⚠️ Known Clinical Limitations

1. **Class Imbalance & Threshold Sensitivity:**
   - In Module 2 (CDC BRFSS), diabetes prevalence is ~13.9%. The standard 0.5 decision threshold prioritizes specificity (98.8%) over sensitivity (9.12%). For clinical screening workflows, decision threshold tuning (e.g. lowering cutoff to 0.20) is recommended to boost sensitivity above 75%.
2. **External Site Distribution Shift:**
   - As quantified in the Cleveland-to-Hungarian cross-site test, model sensitivity drops by 25.2% on external clinical sites due to variance in local imaging protocols and diagnostic practices.
3. **Self-Reported Telehealth Survey Data:**
   - The CDC BRFSS dataset relies on self-reported phone survey responses rather than direct lab-verified HbA1c, fasting glucose, or oral glucose tolerance tests.
4. **Linear Boundary Limitations:**
   - While Logistic Regression guarantees transparent mathematical attribution, it cannot capture higher-order non-linear biomarker interactions without explicit polynomial feature engineering.

---

## 🔮 Future Work & Architectural Evolution

### 1. Module 3: Early Multi-Disease Biomarker Screening (Planned)
- **Objective:** Simultaneous early prediction of metabolic syndrome, Chronic Kidney Disease (CKD), and Non-Alcoholic Fatty Liver Disease (NAFLD).
- **Architecture:** Multi-task deep representation learning using shared latent representations with disease-specific classification heads.
- **Data Source:** Integration with UK Biobank metabolomic (NMR) and proteomic (Olink) blood panels.

### 2. Module 4: ICU Decompensation & Deterioration Prediction (Planned)
- **Objective:** Real-time continuous trajectory monitoring for septic shock and acute respiratory distress.
- **Architecture:** Bidirectional Long Short-Term Memory (BiLSTM) with temporal attention mechanisms over irregularly-sampled vital sign time-series.
- **Data Source:** PhysioNet MIMIC-IV critical care telemetry.

### 3. Production Infrastructure Migration
- **Database:** Migrate SQLite prediction audit logs to **PostgreSQL** with connection pooling (`asyncpg`), partitioning on timestamp, and Alembic migrations.
- **Frontend:** Migrate the Streamlit prototype to a decoupled **React + TypeScript + Tailwind CSS** single-page application communicating with FastAPI via JWT-authenticated REST APIs and WebSocket telemetry.
