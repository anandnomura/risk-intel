import json
import logging
from typing import Dict, List, Any, Optional

import numpy as np

from app.ml.features import FEATURE_NAMES, RCA_CLASSES
from app.ml.model import get_model, get_model_version

logger = logging.getLogger(__name__)


def _get_explainer():
    import shap
    model = get_model()
    if model is None:
        return None
    return shap.TreeExplainer(model)


_explainer = None


def _lazy_explainer():
    global _explainer
    if _explainer is None:
        _explainer = _get_explainer()
    return _explainer


def explain_prediction(feature_values: List[float]) -> Dict[str, Any]:
    """Compute SHAP values for a single prediction."""
    import shap
    explainer = _lazy_explainer()
    if explainer is None:
        return _fallback_explanation(feature_values)

    X = np.array(feature_values, dtype=np.float32).reshape(1, -1)
    try:
        shap_values = explainer.shap_values(X)  # shape: (n_classes, 1, n_features)
        model = get_model()
        proba = model.predict_proba(X)[0]
        no_incident_idx = RCA_CLASSES.index("NO_INCIDENT")
        incident_proba = proba.copy()
        incident_proba[no_incident_idx] = 0.0
        pred_class_idx = int(np.argmax(incident_proba)) if sum(incident_proba) > 0.1 else no_incident_idx

        if isinstance(shap_values, list):
            class_shap = shap_values[pred_class_idx][0]
        else:
            class_shap = shap_values[0]

        feature_importances = [
            {"feature": FEATURE_NAMES[i], "shap_value": round(float(class_shap[i]), 4), "feature_value": round(float(feature_values[i]), 3)}
            for i in range(len(FEATURE_NAMES))
        ]
        feature_importances.sort(key=lambda x: abs(x["shap_value"]), reverse=True)
        top_factors = _build_human_explanation(feature_importances, feature_values)

        return {
            "feature_importances": feature_importances,
            "top_risk_factors": top_factors["phrases"],
            "human_explanation": top_factors["explanation"],
            "model_version": get_model_version(),
        }
    except Exception as e:
        logger.warning("SHAP computation failed: %s", e)
        return _fallback_explanation(feature_values)


def _build_human_explanation(feature_importances: List[Dict], feature_values: List[float]) -> Dict:
    """Convert SHAP values into human-readable risk phrases."""
    phrases = []
    positive_factors = [f for f in feature_importances if f["shap_value"] > 0.01][:5]

    label_map = {
        "criticality": ("High application criticality", lambda v: f"criticality={int(v)}/5"),
        "operational_maturity": ("Low operational maturity", lambda v: f"maturity={int(v)}/5"),
        "observability_score": ("Weak observability coverage", lambda v: f"obs_score={int(v)}/5"),
        "support_maturity": ("Immature support processes", lambda v: f"support={int(v)}/5"),
        "deployment_frequency": ("Infrequent deployments increase risk", lambda v: f"freq={int(v)}/5"),
        "vendor_dependency_score": ("High vendor dependency", lambda v: f"vendor_score={int(v)}/5"),
        "shared_infrastructure": ("Shared infrastructure in scope", lambda v: "shared=Yes"),
        "emergency_change": ("Emergency change bypasses gates", lambda v: "emergency=Yes"),
        "infra_change": ("Infrastructure change in scope", lambda v: "infra=Yes"),
        "db_change": ("Database change detected", lambda v: "db=Yes"),
        "schema_change": ("Database schema migration", lambda v: "schema=Yes"),
        "vendor_dependency": ("Vendor dependency involved", lambda v: "vendor=Yes"),
        "release_size": ("Large release scope", lambda v: f"size={int(v)}/10"),
        "test_coverage_score": ("Insufficient test coverage", lambda v: f"coverage={int(v*100)}%"),
        "observability_ready": ("Not observability-ready", lambda v: "obs_ready=No"),
        "deployment_window_risk": ("High-risk deployment window", lambda v: "window=High Risk"),
        "prior_incident_count": ("Prior incidents on this application", lambda v: f"prior_incidents={int(v)}"),
        "prior_avg_mttr": ("Historical high MTTR", lambda v: f"avg_mttr={int(v)}min"),
    }

    for factor in positive_factors:
        feat = factor["feature"]
        shap_val = factor["shap_value"]
        val = factor["feature_value"]
        if feat in label_map:
            label, detail_fn = label_map[feat]
            phrases.append(f"{label} (+{int(shap_val * 100)}) — {detail_fn(val)}")

    if not phrases:
        phrases = ["No dominant risk factors identified"]

    explanation = "Predicted High Risk Because:\n" + "\n".join(f"- {p}" for p in phrases) if phrases[0] != "No dominant risk factors identified" else "No significant risk factors detected — low risk prediction."

    return {"phrases": phrases, "explanation": explanation}


def _fallback_explanation(feature_values: List[float]) -> Dict:
    """Rule-based explanation when SHAP is unavailable."""
    feat = dict(zip(FEATURE_NAMES, feature_values))
    phrases = []

    if feat.get("emergency_change", 0) > 0.5:
        phrases.append("Emergency change bypasses normal governance (+25)")
    if feat.get("schema_change", 0) > 0.5:
        phrases.append("Database schema migration with rollback complexity (+20)")
    if feat.get("test_coverage_score", 0.5) < 0.4:
        phrases.append(f"Low test coverage at {int(feat.get('test_coverage_score', 0)*100)}% (+15)")
    if feat.get("vendor_dependency", 0) > 0.5:
        phrases.append("External vendor dependency introduces uncertainty (+12)")
    if feat.get("operational_maturity", 3) <= 2:
        phrases.append(f"Low operational maturity ({int(feat.get('operational_maturity',2))}/5) (+10)")

    if not phrases:
        phrases = ["Risk within acceptable bounds — no dominant factors"]

    return {
        "feature_importances": [
            {"feature": FEATURE_NAMES[i], "shap_value": 0.0, "feature_value": round(float(feature_values[i]), 3)}
            for i in range(len(feature_values))
        ],
        "top_risk_factors": phrases,
        "human_explanation": "Predicted Risk Factors:\n" + "\n".join(f"- {p}" for p in phrases),
        "model_version": get_model_version(),
    }


def generate_shap_summary_json(feature_values: List[float]) -> str:
    result = explain_prediction(feature_values)
    return json.dumps({
        "top_risk_factors": result["top_risk_factors"],
        "model_version": result["model_version"],
    })


def invalidate_explainer_cache() -> None:
    """Call after model retraining to reset cached explainer."""
    global _explainer
    _explainer = None
