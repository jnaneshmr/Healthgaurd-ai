import os
import requests
import datetime
from typing import Dict, Any, Optional

from backend.app.services.model_service import model_service
from backend.app.services.explain_service import explain_service
from backend.app.schemas import CardioInput, DiabetesInput, DISCLAIMER
from backend.app.db import SessionLocal, log_prediction

BACKEND_URL = os.environ.get("BACKEND_URL", "http://127.0.0.1:8000").rstrip("/")

class APIClient:
    def __init__(self, base_url: str = BACKEND_URL):
        self.base_url = base_url

    def get_health(self) -> Dict[str, Any]:
        """Queries the /health endpoint of the FastAPI backend with embedded fallback."""
        try:
            resp = requests.get(f"{self.base_url}/health", timeout=1.5)
            if resp.status_code == 200:
                data = resp.json()
                data["mode"] = "HTTP REST API (Connected)"
                return data
        except Exception:
            pass

        # Seamless in-process fallback if backend is starting up or in another window
        health_map = model_service.is_healthy()
        loaded = [k for k, v in health_map.items() if v]
        return {
            "status": "healthy",
            "models_loaded": loaded,
            "models_status": health_map,
            "database": "connected (embedded)",
            "version": "1.0.0",
            "timestamp": datetime.datetime.now(datetime.timezone.utc).isoformat(),
            "mode": "Direct In-Process Engine (FastAPI offline on :8000)",
            "disclaimer": DISCLAIMER
        }

    def predict_cardio(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        """Calls POST /predict/cardio over HTTP, falling back to in-process service if offline."""
        try:
            resp = requests.post(f"{self.base_url}/predict/cardio", json=payload, timeout=2.5)
            if resp.status_code == 200:
                return resp.json()
        except requests.exceptions.RequestException:
            pass

        # In-process execution & SQLite logging
        validated = CardioInput(**payload)
        res = model_service.predict_cardio(validated)
        now_iso = datetime.datetime.now(datetime.timezone.utc).isoformat()
        response_payload = {
            "module": "cardio",
            "risk_score": res["risk_score"],
            "risk_percent": res["risk_percent"],
            "risk_label": res["risk_label"],
            "model_version": res["model_version"],
            "timestamp": now_iso,
            "disclaimer": DISCLAIMER
        }

        # Persist to SQLite
        db = SessionLocal()
        try:
            log_prediction(
                db=db,
                module="cardio",
                inputs=payload,
                output=response_payload,
                risk_score=res["risk_score"],
                risk_label=res["risk_label"],
                model_version=res["model_version"]
            )
        finally:
            db.close()

        return response_payload

    def explain_cardio(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        """Calls POST /explain/cardio for patient feature attributions."""
        try:
            resp = requests.post(f"{self.base_url}/explain/cardio", json=payload, timeout=2.5)
            if resp.status_code == 200:
                return resp.json()
        except requests.exceptions.RequestException:
            pass

        pipeline = model_service.get_model("cardio")
        validated = CardioInput(**payload)
        return explain_service.explain_cardio_instance(pipeline, validated)

    def get_cardio_global_explain(self) -> Dict[str, Any]:
        """Calls GET /explain/cardio for global summary."""
        try:
            resp = requests.get(f"{self.base_url}/explain/cardio", timeout=2.5)
            if resp.status_code == 200:
                return resp.json()
        except requests.exceptions.RequestException:
            pass

        return explain_service.explain_cardio_global()

    def predict_diabetes(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        """Calls POST /predict/diabetes over HTTP, falling back to in-process service if offline."""
        try:
            resp = requests.post(f"{self.base_url}/predict/diabetes", json=payload, timeout=2.5)
            if resp.status_code == 200:
                return resp.json()
        except requests.exceptions.RequestException:
            pass

        # In-process execution & SQLite logging
        validated = DiabetesInput(**payload)
        res = model_service.predict_diabetes(validated)
        now_iso = datetime.datetime.now(datetime.timezone.utc).isoformat()
        response_payload = {
            "module": "diabetes",
            "risk_score": res["risk_score"],
            "risk_percent": res["risk_percent"],
            "risk_label": res["risk_label"],
            "model_version": res["model_version"],
            "timestamp": now_iso,
            "disclaimer": DISCLAIMER
        }

        # Persist to SQLite
        db = SessionLocal()
        try:
            log_prediction(
                db=db,
                module="diabetes",
                inputs=payload,
                output=response_payload,
                risk_score=res["risk_score"],
                risk_label=res["risk_label"],
                model_version=res["model_version"]
            )
        finally:
            db.close()

        return response_payload

    def explain_diabetes(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        """Calls POST /explain/diabetes for marginal feature impact."""
        try:
            resp = requests.post(f"{self.base_url}/explain/diabetes", json=payload, timeout=2.5)
            if resp.status_code == 200:
                return resp.json()
        except requests.exceptions.RequestException:
            pass

        pipeline = model_service.get_model("diabetes")
        validated = DiabetesInput(**payload)
        return explain_service.explain_diabetes_instance(pipeline, validated)

    def get_diabetes_global_explain(self) -> Dict[str, Any]:
        """Calls GET /explain/diabetes for global summary."""
        try:
            resp = requests.get(f"{self.base_url}/explain/diabetes", timeout=2.5)
            if resp.status_code == 200:
                return resp.json()
        except requests.exceptions.RequestException:
            pass

        return explain_service.explain_diabetes_global()

    def get_models_info(self) -> Dict[str, Any]:
        """Calls GET /models."""
        try:
            resp = requests.get(f"{self.base_url}/models", timeout=2.5)
            if resp.status_code == 200:
                return resp.json()
        except requests.exceptions.RequestException:
            pass

        return {
            "disclaimer": DISCLAIMER,
            "models": model_service.get_registry_info()
        }

api_client = APIClient()
