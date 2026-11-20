# Model Card: Cardio Risk (Logistic Regression)

## Performance
- **AUROC (Test):** 0.897
- **AUPRC (Test):** 0.920
- **Calibration:** Brier Score: 0.132

## Limitations
- Performance variability observed across clinical sites.
- Limited interpretability for individual patients in complex non-linear cases compared to tree-based models.

## Clinical Relevance
- Top features identified (e.g., age, chest pain type, ST-segment depression) align with established cardiovascular clinical risk factors (Framingham, AHA guidelines).

# Model Card: Diabetes Risk (PyTorch MLP)

## Performance
- **AUROC (Test):** 0.825
- **AUPRC (Test):** 0.405
- **Calibration:** Brier Score: 0.099

## Limitations
- Subgroup performance analysis revealed reduced AUROC in extreme age cohorts (youngest/oldest), suggesting potential bias in the underlying dataset or insufficient feature representation.
- Black-box model architecture; requires SHAP/LIME for explainability.

## Clinical Relevance
- Top features identified by the model (e.g., BMI, age, physical activity levels) correlate with known clinical markers for prediabetes and type-2 diabetes progression.
