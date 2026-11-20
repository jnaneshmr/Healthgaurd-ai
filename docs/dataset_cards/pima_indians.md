# Dataset Card: Pima Indians Diabetes Database

## Source
- **Origin:** National Institute of Diabetes and Digestive and Kidney Diseases / Kaggle / UCI
- **URL:** https://www.kaggle.com/datasets/uciml/pima-indians-diabetes-database

## Size & Structure
- **Total Rows:** 768 female patients of Pima Indian heritage.
- **Features:** 8 diagnostic measurements (Pregnancies, Glucose, BloodPressure, SkinThickness, Insulin, BMI, DiabetesPedigreeFunction, Age).
- **Target Definition:** Binary outcome (0 = non-diabetic, 1 = diabetic).

## Characteristics & Known Limitations
- **Demographics:** Highly specific population (females of Pima Indian heritage aged 21+). Limited external generalizability to broader populations.
- **Missingness / Implausible Values:** Zero values in `Glucose`, `BloodPressure`, `SkinThickness`, `Insulin`, and `BMI` are biologically impossible and were treated as missing (NaN) and imputed during preprocessing.

## Leakage Review
- No direct target leakage identified. All features represent physiological or clinical test attributes.
