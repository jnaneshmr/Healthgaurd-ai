import pandas as pd
import numpy as np
import yaml
import json
import os
import joblib
from sklearn.model_selection import StratifiedKFold, RandomizedSearchCV, train_test_split
from sklearn.pipeline import Pipeline
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier
from xgboost import XGBClassifier
from ml.diabetes.prepare_data import prepare_diabetes_data
from ml.common.preprocessing import build_preprocessor
from ml.common.cv import SklearnPyTorchMLP
from ml.common.metrics import compute_metrics, bootstrap_auroc_ci

def train_diabetes_models():
    df, config = prepare_diabetes_data()
    seed = config.get('seed', 42)
    target_col = config['data']['target']

    # Split train/test FIRST (stratified, fixed seed=42)
    train_df, test_df = train_test_split(df, test_size=0.2, stratify=df[target_col], random_state=seed)

    X_train = train_df.drop(columns=[target_col])
    y_train = train_df[target_col].values

    X_test = test_df.drop(columns=[target_col])
    y_test = test_df[target_col].values

    # Define numerical and categorical features based on CDC dataset columns
    # CDC dataset has features like HighBP, HighChol, BMI, Age, Sex, Education, Income, etc.
    numerical_features = ['BMI', 'MentHlth', 'PhysHlth', 'Age', 'Education', 'Income']
    categorical_features = [col for col in X_train.columns if col not in numerical_features]

    implausible_map = config['data'].get('implausible_values', {})

    preprocessor = build_preprocessor(numerical_features, categorical_features, implausible_map)

    models = {
        "logistic_regression": (LogisticRegression(max_iter=1000, random_state=seed), {'model__C': [0.01, 0.1, 1.0, 10.0]}),
        "random_forest": (RandomForestClassifier(random_state=seed), {'model__n_estimators': [100, 200], 'model__max_depth': [None, 10, 20]}),
        "xgboost": (XGBClassifier(scale_pos_weight=float((y_train == 0).sum() / (y_train == 1).sum()), random_state=seed),
                    {'model__n_estimators': [100, 200], 'model__learning_rate': [0.01, 0.1], 'model__max_depth': [3, 5, 7]}),
        "mlp": (SklearnPyTorchMLP(), {'model__hidden_dim': [32, 64], 'model__epochs': [30, 50]})
    }

    cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=seed)
    results = {}
    best_model_name = None
    best_cv_score = -1
    best_pipeline = None

    os.makedirs(config['paths']['artifacts_dir'], exist_ok=True)
    os.makedirs(config['paths']['reports_dir'], exist_ok=True)

    for name, (estimator, param_grid) in models.items():
        print(f"Training {name} with RandomizedSearchCV...")
        pipeline = Pipeline(steps=[
            ('preprocessor', preprocessor),
            ('model', estimator)
        ])

        search = RandomizedSearchCV(pipeline, param_distributions=param_grid, n_iter=3, cv=cv, scoring='roc_auc', random_state=seed, n_jobs=-1)
        search.fit(X_train, y_train)

        print(f"Best CV AUROC for {name}: {search.best_score_:.4f}")

        if search.best_score_ > best_cv_score:
            best_cv_score = search.best_score_
            best_model_name = name
            best_pipeline = search.best_estimator_

        # Evaluate on test set
        y_pred = search.predict(X_test)
        y_prob = search.predict_proba(X_test)[:, 1]

        metrics = compute_metrics(y_test, y_pred, y_prob)
        ci_lower, ci_upper = bootstrap_auroc_ci(y_test, y_prob)
        metrics['auroc_ci_95'] = [ci_lower, ci_upper]

        results[name] = {
            "best_params": search.best_params_,
            "cv_auroc": float(search.best_score_),
            "test_metrics": metrics
        }

    # Save best model pipeline
    joblib.dump(best_pipeline, os.path.join(config['paths']['artifacts_dir'], "best_diabetes_pipeline.joblib"))

    # Save reports
    with open(os.path.join(config['paths']['reports_dir'], "metrics.json"), 'w') as f:
        json.dump(results, f, indent=4)

    print(f"\nBest Model for Diabetes: {best_model_name} with CV AUROC {best_cv_score:.4f}")

    # Subgroup performance check (by Sex and Age if available in test set)
    print("\n--- Subgroup Performance Check ---")
    subgroup_results = {}
    if 'Sex' in test_df.columns:
        for sex_val, sex_name in [(0, 'Female'), (1, 'Male')]:
            sub_df = test_df[test_df['Sex'] == sex_val]
            if len(sub_df) > 10:
                X_sub = sub_df.drop(columns=[target_col])
                y_sub = sub_df[target_col].values
                y_sub_pred = best_pipeline.predict(X_sub)
                y_sub_prob = best_pipeline.predict_proba(X_sub)[:, 1]
                subgroup_results[f"sex_{sex_name}"] = compute_metrics(y_sub, y_sub_pred, y_sub_prob)
                print(f"AUROC for Sex ({sex_name}): {subgroup_results[f'sex_{sex_name}']['auroc']:.4f}")

    if 'Age' in test_df.columns:
        # Age in CDC BRFSS is categorized into 13 levels (1=18-24, 13=80+)
        for age_group in [1, 7, 13]:
            sub_df = test_df[test_df['Age'] == age_group]
            if len(sub_df) > 10:
                X_sub = sub_df.drop(columns=[target_col])
                y_sub = sub_df[target_col].values
                y_sub_pred = best_pipeline.predict(X_sub)
                y_sub_prob = best_pipeline.predict_proba(X_sub)[:, 1]
                subgroup_results[f"age_category_{age_group}"] = compute_metrics(y_sub, y_sub_pred, y_sub_prob)
                print(f"AUROC for Age Category {age_group}: {subgroup_results[f'age_category_{age_group}']['auroc']:.4f}")

    with open(os.path.join(config['paths']['reports_dir'], "subgroup_metrics.json"), 'w') as f:
        json.dump(subgroup_results, f, indent=4)

if __name__ == "__main__":
    train_diabetes_models()
