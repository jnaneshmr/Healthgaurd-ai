# Dataset Card: CDC Diabetes Health Indicators

## Source
- **Origin:** UCI Machine Learning Repository (ID: 891), originally from CDC BRFSS (Behavioral Risk Factor Surveillance System) 2015.
- **URL:** https://archive.ics.uci.edu/dataset/891/cdc+diabetes+health+indicators

## Size & Structure
- **Total Rows:** 253,680 survey responses.
- **Features:** 22 indicators including demographic data, general health status, and lifestyle risk factors.
- **Target Definition:** `Diabetes_binary` (0 = no diabetes, 1 = prediabetes or diabetes).

## Class Balance
- Imbalanced dataset: ~218,334 non-diabetes (0) vs ~35,346 diabetes (1).
- Handled via class weights (`scale_pos_weight` for XGBoost / class_weight='balanced' for logistic regression/random forest).

## Missingness & Implausible Values
- Clean survey data with 0 missing values in the processed export.
- Checked for implausible zero values in biometric indicators (e.g., BMI = 0); none found in this extract.

## Leakage Review
- Survey-based features collected concurrently. No direct outcome leakage identified.
