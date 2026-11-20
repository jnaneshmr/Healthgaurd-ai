import json
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from backend.app.main import app
from backend.app.db import Base, get_db, PredictionLog
from backend.app.schemas import DISCLAIMER

# Keep API tests isolated from any existing SQLite files or records.
test_engine = create_engine(
    "sqlite://",
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=test_engine)

def override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()

# Override app dependency
app.dependency_overrides[get_db] = override_get_db

@pytest.fixture(scope="session", autouse=True)
def setup_test_db():
    Base.metadata.create_all(bind=test_engine)
    yield
    Base.metadata.drop_all(bind=test_engine)

@pytest.fixture(scope="module")
def client():
    # Using TestClient within context manager runs the FastAPI lifespan startup event
    with TestClient(app) as test_client:
        yield test_client


# ==========================================
# 1. Health & Metadata Tests
# ==========================================

def test_health_endpoint(client):
    response = client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"
    assert "cardio" in data["models_loaded"]
    assert "diabetes" in data["models_loaded"]
    assert data["database"] == "connected"
    assert data["version"] == "1.0.0"
    assert DISCLAIMER in data["disclaimer"]


def test_openapi_disclaimer_present():
    assert DISCLAIMER in app.description
    assert "NOT A MEDICAL DEVICE" in app.description


def test_models_registry_endpoint(client):
    response = client.get("/models")
    assert response.status_code == 200
    data = response.json()
    assert DISCLAIMER in data["disclaimer"]
    assert "cardio" in data["models"]
    assert "diabetes" in data["models"]

    # Verify Cardio model card & metrics
    cardio = data["models"]["cardio"]
    assert cardio["model_type"].startswith("Logistic Regression")
    assert "best_cv_score" in cardio
    assert cardio["test_metrics"]["auroc"] > 0.85
    assert "auroc_ci_95" in cardio["test_metrics"]
    assert "cross_site_evaluation" in cardio["validation_checks"]

    # Verify Diabetes model card & metrics
    diabetes = data["models"]["diabetes"]
    assert "PyTorch" in diabetes["model_type"]
    assert diabetes["test_metrics"]["auroc"] > 0.80
    assert "subgroup_performance" in diabetes["validation_checks"]


# ==========================================
# 2. Cardio Prediction Tests
# ==========================================

def test_predict_cardio_high_risk(client):
    # Patient profile with high risk markers: advanced age, typical angina, elevated BP, low max HR, ST depression
    payload = {
        "age": 67.0,
        "sex": 1,
        "cp": 3,
        "trestbps": 165.0,
        "chol": 290.0,
        "fbs": 1,
        "restecg": 2,
        "thalach": 110.0,
        "exang": 1,
        "oldpeak": 2.8,
        "slope": 2,
        "ca": 2,
        "thal": 3
    }
    response = client.post("/predict/cardio", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert data["module"] == "cardio"
    assert 0.0 <= data["risk_score"] <= 1.0
    assert data["risk_score"] > 0.5
    assert data["risk_label"] == "High Risk"
    assert data["model_version"] == "1.0.0"
    assert DISCLAIMER in data["disclaimer"]


def test_predict_cardio_low_risk(client):
    # Healthy adult profile: younger age, normal BP, high exercise heart rate, no ST depression
    payload = {
        "age": 35.0,
        "sex": 0,
        "cp": 0,
        "trestbps": 110.0,
        "chol": 160.0,
        "fbs": 0,
        "restecg": 0,
        "thalach": 180.0,
        "exang": 0,
        "oldpeak": 0.0,
        "slope": 0,
        "ca": 0,
        "thal": 1
    }
    response = client.post("/predict/cardio", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert data["module"] == "cardio"
    assert data["risk_score"] < 0.5
    assert data["risk_label"] == "Low Risk"


@pytest.mark.parametrize("invalid_field, invalid_val", [
    ("age", 15.0),    # Pediatric (< 18)
    ("age", 150.0),   # Super-centenarian (> 120)
    ("trestbps", 30.0),  # Shock / physiologically incompatible (< 50)
    ("trestbps", 300.0), # Extreme unrecorded (> 250)
    ("chol", 30.0),      # Unphysiologically low (< 50)
    ("chol", 700.0),     # Exceeds laboratory max (> 600)
    ("thalach", 40.0),   # Extreme bradycardia (< 50)
    ("thalach", 250.0),  # Exceeds max cardiac limit (> 230)
    ("sex", 3),          # Binary categorical
    ("oldpeak", 15.0),   # ST depression > 10 mm
])
def test_predict_cardio_clinical_validation_errors(client, invalid_field, invalid_val):
    base_payload = {
        "age": 55.0, "sex": 1, "cp": 1, "trestbps": 125.0, "chol": 210.0,
        "fbs": 0, "restecg": 0, "thalach": 150.0, "exang": 0,
        "oldpeak": 0.5, "slope": 1, "ca": 0, "thal": 2
    }
    base_payload[invalid_field] = invalid_val
    response = client.post("/predict/cardio", json=base_payload)
    assert response.status_code == 422


# ==========================================
# 3. Diabetes Prediction Tests
# ==========================================

def test_predict_diabetes_valid(client):
    payload = {
        "HighBP": 1,
        "HighChol": 1,
        "CholCheck": 1,
        "BMI": 33.5,
        "Smoker": 1,
        "Stroke": 0,
        "HeartDiseaseorAttack": 0,
        "PhysActivity": 0,
        "Fruits": 0,
        "Veggies": 0,
        "HvyAlcoholConsump": 0,
        "AnyHealthcare": 1,
        "NoDocbcCost": 0,
        "GenHlth": 4,
        "MentHlth": 3.0,
        "PhysHlth": 8.0,
        "DiffWalk": 1,
        "Sex": 1,
        "Age": 10,
        "Education": 4,
        "Income": 4
    }
    response = client.post("/predict/diabetes", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert data["module"] == "diabetes"
    assert 0.0 <= data["risk_score"] <= 1.0
    assert "risk_label" in data
    assert data["model_version"] == "1.0.0"
    assert DISCLAIMER in data["disclaimer"]


@pytest.mark.parametrize("invalid_field, invalid_val", [
    ("BMI", 5.0),    # Unviable (< 10)
    ("BMI", 95.0),   # Implausible (> 70)
    ("GenHlth", 0),  # Scale is 1-5
    ("GenHlth", 6),  # Scale is 1-5
    ("Age", 0),      # Scale is 1-13
    ("Age", 14),     # Scale is 1-13
    ("MentHlth", 35.0), # Past 30 days max is 30
    ("HighBP", 2),   # Binary flag
])
def test_predict_diabetes_clinical_validation_errors(client, invalid_field, invalid_val):
    base_payload = {
        "HighBP": 0, "HighChol": 0, "CholCheck": 1, "BMI": 24.0, "Smoker": 0,
        "Stroke": 0, "HeartDiseaseorAttack": 0, "PhysActivity": 1, "Fruits": 1,
        "Veggies": 1, "HvyAlcoholConsump": 0, "AnyHealthcare": 1, "NoDocbcCost": 0,
        "GenHlth": 2, "MentHlth": 0.0, "PhysHlth": 0.0, "DiffWalk": 0, "Sex": 0,
        "Age": 6, "Education": 5, "Income": 7
    }
    base_payload[invalid_field] = invalid_val
    response = client.post("/predict/diabetes", json=base_payload)
    assert response.status_code == 422


# ==========================================
# 4. Explainability Tests
# ==========================================

def test_explain_cardio_post(client):
    payload = {
        "age": 62.0, "sex": 1, "cp": 3, "trestbps": 160.0, "chol": 280.0,
        "fbs": 1, "restecg": 1, "thalach": 115.0, "exang": 1,
        "oldpeak": 2.8, "slope": 2, "ca": 2, "thal": 3
    }
    response = client.post("/explain/cardio", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert data["module"] == "cardio"
    assert "method" in data
    assert "top_features" in data
    assert len(data["top_features"]) > 0

    # Ensure top feature has direction and clinical meaning
    top_feat = data["top_features"][0]
    assert "feature" in top_feat
    assert "contribution" in top_feat
    assert top_feat["direction"] in ["increases_risk", "decreases_risk"]
    assert top_feat["clinical_meaning"] is not None
    assert DISCLAIMER in data["disclaimer"]


def test_explain_cardio_get(client):
    response = client.get("/explain/cardio")
    assert response.status_code == 200
    data = response.json()
    assert data["module"] == "cardio"
    assert "global_top_features" in data
    assert "agreement" in data
    assert DISCLAIMER in data["disclaimer"]


def test_explain_diabetes_post(client):
    payload = {
        "HighBP": 1, "HighChol": 1, "CholCheck": 1, "BMI": 34.0, "Smoker": 1,
        "Stroke": 0, "HeartDiseaseorAttack": 0, "PhysActivity": 0, "Fruits": 0,
        "Veggies": 0, "HvyAlcoholConsump": 0, "AnyHealthcare": 1, "NoDocbcCost": 0,
        "GenHlth": 4, "MentHlth": 5.0, "PhysHlth": 10.0, "DiffWalk": 1, "Sex": 1,
        "Age": 10, "Education": 4, "Income": 4
    }
    response = client.post("/explain/diabetes", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert data["module"] == "diabetes"
    assert "method" in data
    assert len(data["top_features"]) > 0

    top_feat = data["top_features"][0]
    assert "feature" in top_feat
    assert top_feat["direction"] in ["increases_risk", "decreases_risk"]
    assert DISCLAIMER in data["disclaimer"]


def test_explain_diabetes_get(client):
    response = client.get("/explain/diabetes")
    assert response.status_code == 200
    data = response.json()
    assert data["module"] == "diabetes"
    assert "global_top_features" in data
    assert DISCLAIMER in data["disclaimer"]


# ==========================================
# 5. SQLite / SQLAlchemy Prediction Logging Tests
# ==========================================

def test_prediction_logging_to_sqlite(client):
    # Make a prediction
    payload = {
        "age": 58.0, "sex": 1, "cp": 2, "trestbps": 140.0, "chol": 240.0,
        "fbs": 0, "restecg": 1, "thalach": 145.0, "exang": 0,
        "oldpeak": 1.5, "slope": 1, "ca": 1, "thal": 2
    }
    response = client.post("/predict/cardio", json=payload)
    assert response.status_code == 200
    pred = response.json()

    # Query the database directly via test session
    db = TestingSessionLocal()
    try:
        log_entry = db.query(PredictionLog).filter(PredictionLog.module == "cardio").order_by(PredictionLog.id.desc()).first()
        assert log_entry is not None
        assert log_entry.module == "cardio"
        assert log_entry.model_version == "1.0.0"
        assert log_entry.risk_score == pytest.approx(pred["risk_score"], 0.0001)
        assert log_entry.risk_label == pred["risk_label"]
        assert log_entry.timestamp is not None

        # Verify parsed input and output JSON strings
        logged_input = json.loads(log_entry.input_data)
        assert logged_input["age"] == 58.0
        assert logged_input["trestbps"] == 140.0

        logged_output = json.loads(log_entry.output_data)
        assert logged_output["risk_score"] == pred["risk_score"]
        assert logged_output["risk_label"] == pred["risk_label"]
    finally:
        db.close()
