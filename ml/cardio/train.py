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
from ml.cardio.prepare_data import prepare_uci_heart_data
from ml.common.preprocessing import build_preprocessor
from ml.common.cv import SklearnPyTorchMLP
from ml.common.metrics import compute_metrics, bootstrap_auroc_ci

def train_cardio_models():
    df, config = prepare_uci_heart_data()
    seed = config.get('seed', 42)

    # Split train/test FIRST (stratified, fixed seed=42)
    train_df, test_df = train_test_split(df, test_size=0.2, stratify=df['target'], random_state=seed)

    X_train = train_df.drop(columns=['target', 'site'])
    y_train = train_df['target'].values

    X_test = test_df.drop(columns=['target', 'site'])
    y_test = test_df['target'].values

    numerical_features = config['features']['numerical']
    categorical_features = config['features']['categorical']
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
    joblib.dump(best_pipeline, os.path.join(config['paths']['artifacts_dir'], "best_cardio_pipeline.joblib"))

    # Save reports
    with open(os.path.join(config['paths']['reports_dir'], "metrics.json"), 'w') as f:
        json.dump(results, f, indent=4)

    print(f"\nBest Model: {best_model_name} with CV AUROC {best_cv_score:.4f}")
    print(f"Results saved to {config['paths']['reports_dir']}/metrics.json")

    # Cross-site evaluation: Train on Cleveland, test on Hungarian
    print("\n--- Cross-Site Evaluation (Cleveland -> Hungarian) ---")
    cleveland_df = train_df[train_df['site'] == 'cleveland'] if 'site' in train_df.columns else pd.DataFrame()
    hungarian_df = test_df[test_df['site'] == 'hungarian'] if 'site' in test_df.columns else pd.DataFrame()

    if not cleveland_df.empty and not hungarian_df.empty:
        X_clev = cleveland_df.drop(columns=['target', 'site'])
        y_clev = cleveland_df['target'].values
        X_hung = hungarian_df.drop(columns=['target', 'site'])
        y_hung = hungarian_df['target'].values

        # Train best model on Cleveland only
        best_pipeline.fit(X_clev, y_clev)
        y_hung_prob = best_pipeline.predict_proba(X_hung)[:, 1]
        y_hung_pred = best_pipeline.predict(X_hung)
        cross_site_metrics = compute_metrics(y_hung, y_hung_pred, y_hung_prob)
        print(f"Cross-site AUROC (Cleveland -> Hungarian): {cross_site_metrics['auroc']:.4f}")

        with open(os.path.join(config['paths']['reports_dir'], "cross_site_metrics.json"), 'w') as f:
            json.dump(cross_site_metrics, f, indent=4)
    else:
        print("Skipping cross-site evaluation (insufficient site split data in train/test subsets).")

if __name__ == "__main__":
    train_cardio_models()
