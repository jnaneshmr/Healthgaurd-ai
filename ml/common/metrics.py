import numpy as np
from sklearn.metrics import (
    roc_auc_score, average_precision_score, accuracy_score,
    precision_score, recall_score, f1_score, brier_score_loss,
    confusion_matrix, roc_curve, precision_recall_curve
)
from sklearn.calibration import calibration_curve

def compute_metrics(y_true, y_pred, y_prob):
    """
    Computes AUROC, AUPRC, accuracy, precision, recall, F1, Brier score, and confusion matrix.
    """
    cm = confusion_matrix(y_true, y_pred).tolist()

    metrics = {
        "auroc": float(roc_auc_score(y_true, y_prob)),
        "auprc": float(average_precision_score(y_true, y_prob)),
        "accuracy": float(accuracy_score(y_true, y_pred)),
        "precision": float(precision_score(y_true, y_pred, zero_division=0)),
        "recall": float(recall_score(y_true, y_pred, zero_division=0)),
        "f1": float(f1_score(y_true, y_pred, zero_division=0)),
        "brier_score": float(brier_score_loss(y_true, y_prob)),
        "confusion_matrix": cm
    }
    return metrics

def bootstrap_auroc_ci(y_true, y_prob, n_bootstraps=1000, ci=95, seed=42):
    """
    Computes bootstrap confidence interval for AUROC.
    """
    np.random.seed(seed)
    y_true = np.array(y_true)
    y_prob = np.array(y_prob)

    booted_aurocs = []
    n = len(y_true)

    for _ in range(n_bootstraps):
        indices = np.random.randint(0, n, n)
        if len(np.unique(y_true[indices])) < 2:
            continue
        score = roc_auc_score(y_true[indices], y_prob[indices])
        booted_aurocs.append(score)

    alpha = (100 - ci) / 2.0
    lower = np.percentile(booted_aurocs, alpha)
    upper = np.percentile(booted_aurocs, 100 - alpha)

    return float(lower), float(upper)
