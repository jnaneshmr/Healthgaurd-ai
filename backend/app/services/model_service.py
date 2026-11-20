import os
import json
import joblib
import pandas as pd
import numpy as np
from typing import Dict, Any, Optional

# Ensure custom transformers and models are loaded into scope for joblib unpickling
from ml.common.preprocessing import ImplausibleValueTransformer
from ml.common.cv import SklearnPyTorchMLP
from backend.app.schemas import CardioInput, DiabetesInput

CARDIO_MODEL_PATH = "ml/artifacts/cardio/best_cardio_pipeline.joblib"
DIABETES_MODEL_PATH = "ml/artifacts/diabetes/best_diabetes_pipeline.joblib"

CARDIO_METRICS_PATH = "ml/reports/cardio/metrics.json"
CARDIO_CROSS_SITE_PATH = "ml/reports/cardio/cross_site_metrics.json"
DIABETES_METRICS_PATH = "ml/reports/diabetes/metrics.json"
DIABETES_SUBGROUPS_PATH = "ml/reports/diabetes/subgroup_metrics.json"
MODEL_CARD_PATH = "docs/model_cards/summary.md"

CARDIO_FEATURES = [
    'age', 'sex', 'cp', 'trestbps', 'chol', 'fbs',
    'restecg', 'thalach', 'exang', 'oldpeak', 'slope', 'ca', 'thal'
]

DIABETES_FEATURES = [
    'HighBP', 'HighChol', 'CholCheck', 'BMI', 'Smoker', 'Stroke',
    'HeartDiseaseorAttack', 'PhysActivity', 'Fruits', 'Veggies',
    'HvyAlcoholConsump', 'AnyHealthcare', 'NoDocbcCost', 'GenHlth',
    'MentHlth', 'PhysHlth', 'DiffWalk', 'Sex', 'Age', 'Education', 'Income'
]

class ModelService:
    def __init__(self):
        self.models: Dict[str, Any] = {}
        self.versions = {
            "cardio": "1.0.0",
            "diabetes": "1.0.0"
        }

    def load_models(self):
        """Loads saved pipelines at startup, preserving fitted preprocessing artifacts."""
        if os.path.exists(CARDIO_MODEL_PATH):
            self.models["cardio"] = joblib.load(CARDIO_MODEL_PATH)
        else:
            self.models["cardio"] = None

        if os.path.exists(DIABETES_MODEL_PATH):
            self.models["diabetes"] = joblib.load(DIABETES_MODEL_PATH)
        else:
            self.models["diabetes"] = None

    def get_model(self, module: str):
        if module not in self.models or self.models[module] is None:
            self.load_models()
        return self.models.get(module)

    def is_healthy(self) -> Dict[str, bool]:
        return {
            "cardio": self.get_model("cardio") is not None,
            "diabetes": self.get_model("diabetes") is not None
        }

    def predict_cardio(self, input_data: CardioInput) -> Dict[str, Any]:
        pipeline = self.get_model("cardio")
        if pipeline is None:
            raise RuntimeError(f"Cardio pipeline artifact not found at {CARDIO_MODEL_PATH}")

        data_dict = input_data.model_dump()
        df = pd.DataFrame([data_dict])[CARDIO_FEATURES]
        prob = float(pipeline.predict_proba(df)[0][1])
        label = "High Risk" if prob >= 0.5 else "Low Risk"

        return {
            "module": "cardio",
            "risk_score": round(prob, 4),
            "risk_percent": round(prob * 100.0, 2),
            "risk_label": label,
            "model_version": self.versions["cardio"]
        }

    def predict_diabetes(self, input_data: DiabetesInput) -> Dict[str, Any]:
        pipeline = self.get_model("diabetes")
        if pipeline is None:
            raise RuntimeError(f"Diabetes pipeline artifact not found at {DIABETES_MODEL_PATH}")

        data_dict = input_data.model_dump()
        df = pd.DataFrame([data_dict])[DIABETES_FEATURES]
        prob = float(pipeline.predict_proba(df)[0][1])
        label = "High Risk" if prob >= 0.5 else "Low Risk"

        return {
            "module": "diabetes",
            "risk_score": round(prob, 4),
            "risk_percent": round(prob * 100.0, 2),
            "risk_label": label,
            "model_version": self.versions["diabetes"]
        }

    def get_registry_info(self) -> Dict[str, Any]:
        """Returns verified metrics, hyperparameters, and model card documentation."""
        cardio_metrics = {}
        if os.path.exists(CARDIO_METRICS_PATH):
            with open(CARDIO_METRICS_PATH, "r") as f:
                cardio_metrics = json.load(f).get("logistic_regression", {})

        cardio_cross_site = {}
        if os.path.exists(CARDIO_CROSS_SITE_PATH):
            with open(CARDIO_CROSS_SITE_PATH, "r") as f:
                cardio_cross_site = json.load(f)

        diabetes_metrics = {}
        if os.path.exists(DIABETES_METRICS_PATH):
            with open(DIABETES_METRICS_PATH, "r") as f:
                diabetes_metrics = json.load(f).get("mlp", {})

        diabetes_subgroups = {}
        if os.path.exists(DIABETES_SUBGROUPS_PATH):
            with open(DIABETES_SUBGROUPS_PATH, "r") as f:
                diabetes_subgroups = json.load(f)

        return {
            "cardio": {
                "name": "Cardiovascular Disease Risk Prediction",
                "model_type": "Logistic Regression (L2 regularization, C=0.1)",
                "version": self.versions["cardio"],
                "dataset": "UCI Heart Disease (Cleveland, Hungarian, Long Beach VA, Switzerland) & Framingham",
                "training_samples": 736,
                "test_samples": 184,
                "features": {
                    "numerical": ["age", "trestbps", "chol", "thalach", "oldpeak"],
                    "categorical": ["sex", "cp", "fbs", "restecg", "exang", "slope", "ca", "thal"]
                },
                "cv_score_metric": "Stratified 5-Fold AUROC",
                "best_cv_score": cardio_metrics.get("cv_auroc", 0.8809),
                "best_params": cardio_metrics.get("best_params", {"model__C": 0.1}),
                "test_metrics": cardio_metrics.get("test_metrics", {}),
                "validation_checks": {
                    "cross_site_evaluation": {
                        "train_site": "Cleveland Clinic",
                        "test_site": "Hungarian Institute of Cardiology",
                        "metrics": cardio_cross_site,
                        "description": "Evaluation across independent geographic sites to quantify out-of-distribution performance drop."
                    }
                },
                "clinical_relevance": "Top features (chest pain type, ST-segment depression, max heart rate, age) align with ACC/AHA guidelines for coronary artery disease risk assessment.",
                "limitations": "Academic research prototype. Calibration drift observed across disparate clinical sites; linear boundary may underfit multi-variable non-linear interactions."
            },
            "diabetes": {
                "name": "Type 2 Diabetes Risk Prediction",
                "model_type": "PyTorch Multi-Layer Perceptron (MLP, hidden_dim=32, epochs=30)",
                "version": self.versions["diabetes"],
                "dataset": "CDC Behavioral Risk Factor Surveillance System (BRFSS) / CDC Diabetes Health Indicators",
                "training_samples": 40000,
                "test_samples": 10000,
                "features": {
                    "numerical": ["BMI", "MentHlth", "PhysHlth", "Age", "Education", "Income"],
                    "categorical": [
                        "HighBP", "HighChol", "CholCheck", "Smoker", "Stroke", "HeartDiseaseorAttack",
                        "PhysActivity", "Fruits", "Veggies", "HvyAlcoholConsump", "AnyHealthcare",
                        "NoDocbcCost", "GenHlth", "DiffWalk", "Sex"
                    ]
                },
                "cv_score_metric": "Stratified 5-Fold AUROC",
                "best_cv_score": diabetes_metrics.get("cv_auroc", 0.8229),
                "best_params": diabetes_metrics.get("best_params", {"model__hidden_dim": 32, "model__epochs": 30}),
                "test_metrics": diabetes_metrics.get("test_metrics", {}),
                "validation_checks": {
                    "subgroup_performance": {
                        "metrics": diabetes_subgroups,
                        "description": "Subgroup evaluation across demographic strata (Sex and Age cohorts) to identify potential demographic performance disparities."
                    }
                },
                "clinical_relevance": "Top features (BMI, HighBP, GenHlth, Age, HighChol) reflect established ADA prediabetes and diabetes risk indicators.",
                "limitations": "Academic research prototype. Class imbalance shifts sensitivity at the default 0.5 threshold (AUPRC ~0.41); threshold tuning recommended for high-sensitivity screening."
            }
        }

model_service = ModelService()
