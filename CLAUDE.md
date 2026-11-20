# HealthGuard AI: Project Rules

## Context
Academic ML prototype: "HealthGuard AI – Intelligent Predictive Healthcare Analytics Using ML, DL and Explainable AI". NOT a clinically validated system. Deadline: 1 week, so keep scope tight and code simple.

## Scope (implemented)
- Module 1: Cardiovascular risk (UCI Heart Disease + Framingham)
- Module 2: Diabetes risk (Pima Indians + CDC Diabetes Health Indicators/BRFSS)
- Modules 3 (early disease detection) and 4 (ICU deterioration, LSTM) are shown as "Planned / Future Work" only. Do not build them or fake them.

## Stack
Python, scikit-learn, XGBoost, PyTorch (MLP), SHAP, LIME, FastAPI, Streamlit (frontend), SQLite (prediction log). Use Python 3.10+ and a requirements.txt with pinned versions.

## Non-negotiable ML rules
1. NO fake or hardcoded predictions anywhere. Every prediction comes from a trained model loaded from disk.
2. Split train/test FIRST (stratified, fixed seed=42), then fit imputers/scalers on training data only (use sklearn Pipeline/ColumnTransformer).
3. Never tune on the test set. Use CV on the training set for tuning.
4. Treat implausible values (e.g., glucose=0, BMI=0, BP=0) as missing before imputation.
5. Check for label leakage: do not use features that define the target. Document the check.
6. Handle imbalance with class weights (scale_pos_weight for XGBoost). If SMOTE is used, only inside CV folds via imblearn Pipeline.
7. Report AUROC, AUPRC, accuracy, precision, recall, F1, Brier score, confusion matrix, ROC and PR curves, calibration curve. Add bootstrap 95% CIs for AUROC on the test set.
8. Compare: Logistic Regression, Random Forest, XGBoost, PyTorch MLP. Select the best model by CV score, not test score.
9. The same saved preprocessing pipeline is used for training and for the API (no duplicated preprocessing code).
10. Cross-site check for Module 1: train on Cleveland, test on Hungarian, and report the performance drop honestly.
11. Report results exactly as produced. Never inflate or invent numbers. If a dataset can't be downloaded, say so and ask me instead of generating synthetic data.

## Explainability
SHAP (TreeExplainer for tree models, global summary plot + single-patient waterfall) and LIME (tabular) for the best model of each module. Compute SHAP–LIME top-k feature overlap and Spearman rank correlation for a sample of test patients. State in the UI that explanations describe the model, not causation.

## Code standards
- Config in ml/configs/*.yaml (paths, seed, features, hyperparameter grids)
- Reusable functions in ml/common/ (preprocessing, metrics, cv, explain); each module's train.py calls them
- Type hints, docstrings, logging (no print spam), a few pytest tests (no leakage, pipeline sanity, API schema)
- Every script runnable from the repo root: `python -m ml.cardio.train`
- Visible disclaimer in the API docs, the Streamlit app, and the README: "Research prototype. Not a medical device. Not for clinical use."

## Folder structure
healthguard-ai/
├── README.md, requirements.txt, CLAUDE.md, .gitignore
├── data/{raw,processed}/        (git-ignored)
├── ml/{configs,common,cardio,diabetes,artifacts,reports}/
├── backend/app/{main.py,schemas,services,db,routes}/
├── frontend/streamlit_app.py (+ pages/)
├── tests/
├── docs/{dataset_cards,model_cards}/
└── scripts/

## Working style
Work in stages. After each stage, summarize what was done, show key metrics, and list anything uncertain. Ask me before making big decisions. Don't move to the next stage until I say so.
