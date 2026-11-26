import datetime
import logging
import os
from contextlib import asynccontextmanager
from typing import Dict, Any, List

from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import text
from sqlalchemy.orm import Session

from backend.app.schemas import (
    CardioInput,
    DiabetesInput,
    PredictionResponse,
    ExplanationResponse,
    GlobalExplanationResponse,
    HealthResponse,
    ModelsRegistryResponse,
    DISCLAIMER
)
from backend.app.db import get_db, init_db, log_prediction, SessionLocal
from backend.app.services.model_service import model_service
from backend.app.services.explain_service import explain_service

API_DESCRIPTION = f"""
## ⚠️ MEDICAL RESEARCH DISCLAIMER
**{DISCLAIMER}**

HealthGuard AI is an academic clinical analytics and machine learning prototype. 
- **NOT A MEDICAL DEVICE**: This software has not received FDA clearance, CE mark certification, or clinical trial validation.
- **NOT FOR CLINICAL DIAGNOSIS OR TRIAGE**: Outputs must never replace qualified clinical judgment, direct physician evaluation, or standard diagnostic pathways.
- **DECISION SUPPORT ONLY**: All predictions and attributions describe algorithmic associations within research benchmark datasets, not physiological causation.

---
### Endpoints Overview
- **`/predict/cardio`** (POST): Predict cardiovascular risk using the trained & calibrated Logistic Regression pipeline with clinical range checks.
- **`/predict/diabetes`** (POST): Predict type-2 diabetes risk using the PyTorch MLP pipeline with CDC BRFSS lifestyle metrics.
- **`/explain/cardio`** (POST/GET): Deconstruct patient risk into exact log-odds feature attributions; GET returns global SHAP summary.
- **`/explain/diabetes`** (POST/GET): Deconstruct patient risk into marginal counterfactual impacts; GET returns global SHAP summary.
- **`/models`** (GET): Detailed model cards, hyperparameters, cross-validation AUROC, test metrics with 95% CIs, and cross-site/subgroup fairness evaluations.
- **`/health`** (GET): Real-time system health, database readiness, and pipeline load status.
"""

logger = logging.getLogger(__name__)

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup: Initialize DB tables and load trained model pipelines
    init_db()
    model_service.load_models()
    yield
    # Shutdown
    model_service.models.clear()

app = FastAPI(
    title="HealthGuard AI - Clinical Decision Support API",
    description=API_DESCRIPTION,
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan
)

# Streamlit calls the API server-to-server. Explicit local origins keep the API
# safe for browser clients while allowing deployments to configure their UI host.
allowed_origins = [
    origin.strip()
    for origin in os.getenv(
        "CORS_ALLOWED_ORIGINS",
        "http://localhost:8501,http://127.0.0.1:8501",
    ).split(",")
    if origin.strip()
]
app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health", response_model=HealthResponse, tags=["System Health"])
def health():
    """Returns the operational status of the API, loaded ML pipelines, and database connectivity."""
    health_map = model_service.is_healthy()
    loaded_models = [k for k, v in health_map.items() if v]
    try:
        with SessionLocal() as db:
            db.execute(text("SELECT 1"))
        database_status = "connected"
    except Exception:
        logger.exception("Database health check failed")
        database_status = "unavailable"

    return {
        "status": "healthy" if len(loaded_models) == len(health_map) and database_status == "connected" else "degraded",
        "models_loaded": loaded_models,
        "models_status": health_map,
        "database": database_status,
        "version": "1.0.0",
        "timestamp": datetime.datetime.now(datetime.timezone.utc).isoformat(),
        "disclaimer": DISCLAIMER
    }


@app.post("/predict/cardio", response_model=PredictionResponse, tags=["Predictions"])
def predict_cardio(data: CardioInput, db: Session = Depends(get_db)):
    """
    Predicts cardiovascular disease risk based on clinical biomarkers.
    Enforces strict physiological range validation.
    Persists inputs, outputs, risk scores, model version, and timestamp to SQLite.
    """
    try:
        result = model_service.predict_cardio(data)
    except RuntimeError:
        logger.exception("Cardiovascular inference is unavailable")
        raise HTTPException(status_code=status.HTTP_503_SERVICE_UNAVAILABLE, detail="Cardiovascular model is unavailable.")
    except Exception as e:
        logger.exception("Cardiovascular inference failed")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Inference failed.") from e

    now_iso = datetime.datetime.now(datetime.timezone.utc).isoformat()
    response_payload = {
        "module": "cardio",
        "risk_score": result["risk_score"],
        "risk_percent": result["risk_percent"],
        "risk_label": result["risk_label"],
        "model_version": result["model_version"],
        "timestamp": now_iso,
        "disclaimer": DISCLAIMER
    }

    # Log to SQLite with SQLAlchemy
    try:
        log_prediction(
            db=db,
            module="cardio",
            inputs=data.model_dump(),
            output=response_payload,
            risk_score=result["risk_score"],
            risk_label=result["risk_label"],
            model_version=result["model_version"]
        )
    except Exception:
        # Non-fatal logging exception to prevent failing prediction on DB lock
        logger.exception("Failed to log cardiovascular prediction")

    return response_payload


@app.post("/predict/diabetes", response_model=PredictionResponse, tags=["Predictions"])
def predict_diabetes(data: DiabetesInput, db: Session = Depends(get_db)):
    """
    Predicts type-2 diabetes risk based on CDC BRFSS lifestyle and health survey indicators.
    Enforces clinical range validation on BMI, health ratings, and demographics.
    Persists inputs, outputs, risk scores, model version, and timestamp to SQLite.
    """
    try:
        result = model_service.predict_diabetes(data)
    except RuntimeError:
        logger.exception("Diabetes inference is unavailable")
        raise HTTPException(status_code=status.HTTP_503_SERVICE_UNAVAILABLE, detail="Diabetes model is unavailable.")
    except Exception as e:
        logger.exception("Diabetes inference failed")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Inference failed.") from e

    now_iso = datetime.datetime.now(datetime.timezone.utc).isoformat()
    response_payload = {
        "module": "diabetes",
        "risk_score": result["risk_score"],
        "risk_percent": result["risk_percent"],
        "risk_label": result["risk_label"],
        "model_version": result["model_version"],
        "timestamp": now_iso,
        "disclaimer": DISCLAIMER
    }

    # Log to SQLite with SQLAlchemy
    try:
        log_prediction(
            db=db,
            module="diabetes",
            inputs=data.model_dump(),
            output=response_payload,
            risk_score=result["risk_score"],
            risk_label=result["risk_label"],
            model_version=result["model_version"]
        )
    except Exception:
        logger.exception("Failed to log diabetes prediction")

    return response_payload


@app.post("/explain/cardio", response_model=ExplanationResponse, tags=["Explainability"])
def explain_cardio_post(data: CardioInput):
    """
    Provides patient-specific feature attribution for cardiovascular risk prediction.
    Calculates exact log-odds contributions decomposed from the underlying model and preprocessor.
    """
    pipeline = model_service.get_model("cardio")
    if pipeline is None:
        raise HTTPException(status_code=status.HTTP_503_SERVICE_UNAVAILABLE, detail="Cardio model pipeline not loaded.")
    return explain_service.explain_cardio_instance(pipeline, data)


@app.get("/explain/cardio", response_model=GlobalExplanationResponse, tags=["Explainability"])
def explain_cardio_get():
    """
    Returns global explainability insights, key population feature drivers,
    and SHAP-LIME concordance metrics for the cardiovascular risk module.
    """
    return explain_service.explain_cardio_global()


@app.post("/explain/diabetes", response_model=ExplanationResponse, tags=["Explainability"])
def explain_diabetes_post(data: DiabetesInput):
    """
    Provides patient-specific feature attribution for diabetes risk prediction.
    Calculates marginal counterfactual risk impacts against a clinically normal reference baseline.
    """
    pipeline = model_service.get_model("diabetes")
    if pipeline is None:
        raise HTTPException(status_code=status.HTTP_503_SERVICE_UNAVAILABLE, detail="Diabetes model pipeline not loaded.")
    return explain_service.explain_diabetes_instance(pipeline, data)


@app.get("/explain/diabetes", response_model=GlobalExplanationResponse, tags=["Explainability"])
def explain_diabetes_get():
    """
    Returns global explainability insights, key population feature drivers,
    and SHAP-LIME concordance metrics for the diabetes risk module.
    """
    return explain_service.explain_diabetes_global()


@app.get("/models", response_model=ModelsRegistryResponse, tags=["Model Governance & Cards"])
def get_models_info():
    """
    Returns comprehensive model cards and empirical performance metrics:
    - Stratified CV AUROC and optimal hyperparameters
    - Test set AUROC (with bootstrap 95% CIs), AUPRC, Accuracy, Precision, Recall, F1, Brier score
    - Module 1 Cross-site validation (Cleveland -> Hungarian generalization drop)
    - Module 2 Demographic subgroup fairness audit (Sex & Age categories)
    - Clinical guidelines alignment and known limitations
    """
    return {
        "disclaimer": DISCLAIMER,
        "models": model_service.get_registry_info()
    }


# Mount modern React frontend if built
dist_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "frontend-react", "dist")
if os.path.exists(dist_dir):
    from fastapi.staticfiles import StaticFiles
    app.mount("/", StaticFiles(directory=dist_dir, html=True), name="static_frontend")

