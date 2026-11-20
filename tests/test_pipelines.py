import os
import joblib
import numpy as np
import pandas as pd
import pytest
from sklearn.model_selection import train_test_split

from ml.common.preprocessing import ImplausibleValueTransformer
from ml.common.cv import SklearnPyTorchMLP
from ml.cardio.prepare_data import prepare_uci_heart_data
from ml.diabetes.prepare_data import prepare_diabetes_data

CARDIO_PIPELINE_PATH = "ml/artifacts/cardio/best_cardio_pipeline.joblib"
DIABETES_PIPELINE_PATH = "ml/artifacts/diabetes/best_diabetes_pipeline.joblib"

@pytest.fixture(scope="module")
def cardio_pipeline():
    assert os.path.exists(CARDIO_PIPELINE_PATH), f"Cardio pipeline artifact missing at {CARDIO_PIPELINE_PATH}"
    return joblib.load(CARDIO_PIPELINE_PATH)

@pytest.fixture(scope="module")
def diabetes_pipeline():
    assert os.path.exists(DIABETES_PIPELINE_PATH), f"Diabetes pipeline artifact missing at {DIABETES_PIPELINE_PATH}"
    return joblib.load(DIABETES_PIPELINE_PATH)


# ==========================================
# 1. Pipeline Sanity Tests
# ==========================================

def test_cardio_pipeline_sanity(cardio_pipeline):
    sample = pd.DataFrame([{
        "age": 55.0, "sex": 1, "cp": 2, "trestbps": 130.0, "chol": 240.0,
        "fbs": 0, "restecg": 1, "thalach": 145.0, "exang": 0,
        "oldpeak": 1.0, "slope": 1, "ca": 0, "thal": 2
    }])
    probs = cardio_pipeline.predict_proba(sample)
    assert probs.shape == (1, 2)
    assert np.isclose(probs.sum(), 1.0, atol=1e-5)
    assert 0.0 <= probs[0][1] <= 1.0

    pred = cardio_pipeline.predict(sample)
    assert pred[0] in [0, 1]


def test_diabetes_pipeline_sanity(diabetes_pipeline):
    sample = pd.DataFrame([{
        "HighBP": 1, "HighChol": 1, "CholCheck": 1, "BMI": 30.5, "Smoker": 0,
        "Stroke": 0, "HeartDiseaseorAttack": 0, "PhysActivity": 1, "Fruits": 1,
        "Veggies": 1, "HvyAlcoholConsump": 0, "AnyHealthcare": 1, "NoDocbcCost": 0,
        "GenHlth": 3, "MentHlth": 0.0, "PhysHlth": 2.0, "DiffWalk": 0, "Sex": 1,
        "Age": 8, "Education": 5, "Income": 6
    }])
    probs = diabetes_pipeline.predict_proba(sample)
    assert probs.shape == (1, 2)
    assert np.isclose(probs.sum(), 1.0, atol=1e-5)
    assert 0.0 <= probs[0][1] <= 1.0


# ==========================================
# 2. Implausible Value Handling Tests
# ==========================================

def test_implausible_value_transformer():
    implausible_map = {"trestbps": [0], "chol": [0]}
    transformer = ImplausibleValueTransformer(implausible_map=implausible_map)
    df = pd.DataFrame({
        "trestbps": [120, 0, 140],
        "chol": [0, 220, 260]
    })
    transformed = transformer.transform(df)
    assert np.isnan(transformed.loc[1, "trestbps"])
    assert np.isnan(transformed.loc[0, "chol"])
    assert transformed.loc[0, "trestbps"] == 120
    assert transformed.loc[1, "chol"] == 220


def test_pipeline_handles_implausible_zeros(cardio_pipeline):
    # Pass 0 for blood pressure and cholesterol (biologically implausible zeros)
    # The pipeline should treat them as missing, median-impute them, and predict without crashing
    sample_with_zeros = pd.DataFrame([{
        "age": 60.0, "sex": 1, "cp": 3, "trestbps": 0.0, "chol": 0.0,
        "fbs": 0, "restecg": 0, "thalach": 130.0, "exang": 1,
        "oldpeak": 2.0, "slope": 2, "ca": 1, "thal": 3
    }])
    probs = cardio_pipeline.predict_proba(sample_with_zeros)
    assert not np.isnan(probs).any()
    assert 0.0 <= probs[0][1] <= 1.0


# ==========================================
# 3. Data Leakage Verification Tests
# ==========================================

def test_no_cardio_data_leakage():
    df, config = prepare_uci_heart_data()
    train_df, test_df = train_test_split(df, test_size=0.2, stratify=df['target'], random_state=42)

    # 1. Zero index overlap between train and test
    overlap = set(train_df.index).intersection(set(test_df.index))
    assert len(overlap) == 0, "Train and test index overlap detected!"

    # 2. Verify target column and site are not in features passed to model
    pipe = joblib.load(CARDIO_PIPELINE_PATH)
    features_in = list(pipe.feature_names_in_)
    assert "target" not in features_in, "Target leakage into features detected!"
    assert "site" not in features_in, "Site indicator leakage into features detected!"


def test_no_diabetes_data_leakage():
    df, config = prepare_diabetes_data()
    target_col = config['data']['target']
    train_df, test_df = train_test_split(df, test_size=0.2, stratify=df[target_col], random_state=42)

    # 1. Zero index overlap
    overlap = set(train_df.index).intersection(set(test_df.index))
    assert len(overlap) == 0, "Train and test index overlap detected!"

    # 2. Target not in pipeline features
    pipe = joblib.load(DIABETES_PIPELINE_PATH)
    features_in = list(pipe.feature_names_in_)
    assert target_col not in features_in, "Target leakage into diabetes features detected!"
