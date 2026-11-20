import json
import joblib
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.metrics import roc_curve, precision_recall_curve
from sklearn.calibration import calibration_curve

from ml.cardio.prepare_data import prepare_uci_heart_data
from ml.diabetes.prepare_data import prepare_diabetes_data
from ml.common.cv import SklearnPyTorchMLP
from ml.common.preprocessing import ImplausibleValueTransformer

def generate_and_save_curves():
    # 1. Cardio
    print("Generating Cardio curves...")
    df_c, config_c = prepare_uci_heart_data()
    _, test_c = train_test_split(df_c, test_size=0.2, stratify=df_c['target'], random_state=42)
    X_test_c = test_c.drop(columns=['target', 'site'])
    y_test_c = test_c['target'].values

    pipe_c = joblib.load('ml/artifacts/cardio/best_cardio_pipeline.joblib')
    y_prob_c = pipe_c.predict_proba(X_test_c)[:, 1]

    fpr_c, tpr_c, _ = roc_curve(y_test_c, y_prob_c)
    prec_c, rec_c, _ = precision_recall_curve(y_test_c, y_prob_c)
    prob_true_c, prob_pred_c = calibration_curve(y_test_c, y_prob_c, n_bins=10)

    cardio_curves = {
        "roc": {"fpr": fpr_c.tolist(), "tpr": tpr_c.tolist()},
        "pr": {"precision": prec_c.tolist(), "recall": rec_c.tolist()},
        "calibration": {"prob_true": prob_true_c.tolist(), "prob_pred": prob_pred_c.tolist()},
        "baseline_rate": float(np.mean(y_test_c))
    }
    with open('ml/reports/cardio/curves.json', 'w') as f:
        json.dump(cardio_curves, f, indent=2)

    # 2. Diabetes
    print("Generating Diabetes curves...")
    df_d, config_d = prepare_diabetes_data()
    target_col = config_d['data']['target']
    _, test_d = train_test_split(df_d, test_size=0.2, stratify=df_d[target_col], random_state=42)
    X_test_d = test_d.drop(columns=[target_col])
    y_test_d = test_d[target_col].values

    pipe_d = joblib.load('ml/artifacts/diabetes/best_diabetes_pipeline.joblib')
    y_prob_d = pipe_d.predict_proba(X_test_d)[:, 1]

    fpr_d, tpr_d, _ = roc_curve(y_test_d, y_prob_d)
    prec_d, rec_d, _ = precision_recall_curve(y_test_d, y_prob_d)
    prob_true_d, prob_pred_d = calibration_curve(y_test_d, y_prob_d, n_bins=10)

    diabetes_curves = {
        "roc": {"fpr": fpr_d.tolist(), "tpr": tpr_d.tolist()},
        "pr": {"precision": prec_d.tolist(), "recall": rec_d.tolist()},
        "calibration": {"prob_true": prob_true_d.tolist(), "prob_pred": prob_pred_d.tolist()},
        "baseline_rate": float(np.mean(y_test_d))
    }
    with open('ml/reports/diabetes/curves.json', 'w') as f:
        json.dump(diabetes_curves, f, indent=2)

    print("Curves saved successfully!")

if __name__ == "__main__":
    generate_and_save_curves()
