# Dataset Card: UCI Heart Disease

## Source
- **Origin:** UCI Machine Learning Repository (ID: 45)
- **Sites included:** Cleveland, Hungarian, Switzerland, Long Beach VA (combined with a `site` column as required).
- **URL:** https://archive.ics.uci.edu/dataset/45/heart+disease

## Size & Structure
- **Total Rows:** 920 instances across 4 clinical sites.
- **Features:** 14 columns (age, sex, cp, trestbps, chol, fbs, restecg, thalach, exang, oldpeak, slope, ca, thal, target, site).
- **Target Definition:** Original target has values 0 (no presence) to 4 (severe disease). Binarized for binary risk classification (0 vs >=1).

## Missingness & Implausible Values
- Missing values identified and treated: `?` values parsed as NaN. Implausible zeros in `trestbps` and `chol` treated as NaN.
- Significant missingness noted in features like `ca` (611 missing) and `thal` (486 missing), particularly in non-Cleveland sites (Switzerland and Long Beach VA).

## Leakage Review
- Checked features against target definition. No direct leakage identified. `ca` and `thal` are clinical diagnostic features but recorded during initial patient workup, not post-treatment outcomes.

## Known Issues
- High heterogeneity across sites (e.g., Switzerland and VA have high missingness and different patient demographics), making cross-site generalizability (train on Cleveland, test on Hungarian) a rigorous benchmark.
