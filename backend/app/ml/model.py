import os
import json
import logging
import joblib
from pathlib import Path
from typing import Optional, Dict, Any, List, Tuple

import numpy as np
import xgboost as xgb

from app.core.config import settings
from app.ml.features import FEATURE_NAMES, RCA_CLASSES, extract_features

logger = logging.getLogger(__name__)

MODEL_FILE = Path(settings.ML_MODEL_PATH) / "xgb_risk_model.joblib"
META_FILE = Path(settings.ML_MODEL_PATH) / "model_meta.json"

_model: Optional[xgb.XGBClassifier] = None
_model_version: str = "untrained"


def _load_model() -> Optional[xgb.XGBClassifier]:
    global _model, _model_version
    if MODEL_FILE.exists():
        try:
            _model = joblib.load(MODEL_FILE)
            if META_FILE.exists():
                with open(META_FILE) as f:
                    meta = json.load(f)
                _model_version = meta.get("version", "v1")
            logger.info("Loaded ML model version %s", _model_version)
            return _model
        except Exception as e:
            logger.warning("Failed to load model: %s", e)
    return None


def get_model() -> Optional[xgb.XGBClassifier]:
    global _model
    if _model is None:
        _load_model()
    return _model


def get_model_version() -> str:
    return _model_version


def save_model(model: xgb.XGBClassifier, version: str) -> None:
    global _model, _model_version
    os.makedirs(settings.ML_MODEL_PATH, exist_ok=True)
    joblib.dump(model, MODEL_FILE)
    with open(META_FILE, "w") as f:
        json.dump({"version": version, "features": FEATURE_NAMES, "classes": RCA_CLASSES}, f)
    _model = model
    _model_version = version
    logger.info("Saved ML model version %s", version)


def predict(change: Any, app: Any, prior_incident_count: int = 0, prior_avg_mttr: float = 0.0) -> Dict[str, Any]:
    """Run prediction for a change ticket + app. Returns risk scores and RCA."""
    model = get_model()
    if model is None:
        # Return a default prediction if no model is trained yet
        return _fallback_prediction(change)

    features = extract_features(change, app, prior_incident_count, prior_avg_mttr)
    X = features.reshape(1, -1)

    proba = model.predict_proba(X)[0]  # shape: (n_classes,)
    pred_class_idx = int(np.argmax(proba))
    pred_class = RCA_CLASSES[pred_class_idx]
    confidence = float(proba[pred_class_idx])

    # incident_probability = 1 - P(NO_INCIDENT)
    no_incident_idx = RCA_CLASSES.index("NO_INCIDENT")
    incident_probability = float(1.0 - proba[no_incident_idx])

    # risk_score: weighted sum of incident classes (exclude NO_INCIDENT)
    incident_proba = proba.copy()
    incident_proba[no_incident_idx] = 0.0
    risk_score = float(np.sum(incident_proba))

    # If prediction is NO_INCIDENT but incident_probability > 0.4, find highest incident class
    if pred_class == "NO_INCIDENT" and incident_probability > 0.2:
        incident_proba_list = [(RCA_CLASSES[i], float(proba[i])) for i in range(len(RCA_CLASSES)) if i != no_incident_idx]
        incident_proba_list.sort(key=lambda x: x[1], reverse=True)
        pred_rca = incident_proba_list[0][0]
    else:
        pred_rca = pred_class if pred_class != "NO_INCIDENT" else "NO_INCIDENT"

    risk_category = _score_to_category(risk_score)

    rca_probabilities = {RCA_CLASSES[i]: float(proba[i]) for i in range(len(RCA_CLASSES))}

    return {
        "predicted_risk_score": round(risk_score, 4),
        "predicted_risk_category": risk_category,
        "predicted_incident_probability": round(incident_probability, 4),
        "predicted_rca_category": pred_rca,
        "ml_confidence": round(confidence, 4),
        "rca_probabilities": rca_probabilities,
        "feature_values": features.tolist(),
    }


def _score_to_category(score: float) -> str:
    if score >= 0.6:
        return "HIGH"
    elif score >= 0.35:
        return "MEDIUM"
    else:
        return "LOW"


def _fallback_prediction(change: Any) -> Dict[str, Any]:
    """Rule-based fallback when no model is trained."""
    score = 0.1
    if getattr(change, "emergency_change", False):
        score += 0.25
    if getattr(change, "schema_change", False):
        score += 0.2
    if getattr(change, "infra_change", False):
        score += 0.1
    if getattr(change, "vendor_dependency", False):
        score += 0.1
    score = min(0.95, score)

    return {
        "predicted_risk_score": round(score, 4),
        "predicted_risk_category": _score_to_category(score),
        "predicted_incident_probability": round(score * 0.8, 4),
        "predicted_rca_category": "CONFIGURATION_ERROR" if score > 0.3 else "NO_INCIDENT",
        "ml_confidence": 0.5,
        "rca_probabilities": {c: 0.0 for c in RCA_CLASSES},
        "feature_values": [],
    }
