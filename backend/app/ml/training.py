import json
import logging
import uuid
from datetime import datetime
from typing import Optional

import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score
from sklearn.model_selection import train_test_split
import xgboost as xgb

from app.core.config import settings
from app.ml.features import FEATURE_NAMES, RCA_CLASSES, extract_features_from_dict
from app.ml.model import save_model, get_model

logger = logging.getLogger(__name__)


def build_training_dataset(db) -> Optional[pd.DataFrame]:
    """Build feature matrix + labels from historical change tickets and incidents."""
    from app.models.models import ChangeTicket, Incident, Application
    from sqlalchemy import func

    tickets = db.query(ChangeTicket).all()
    if not tickets:
        logger.warning("No change tickets found — cannot build training dataset.")
        return None

    app_map = {a.app_id: a for a in db.query(Application).all()}
    incident_map: dict = {}
    for inc in db.query(Incident).all():
        if inc.linked_change_id:
            incident_map[inc.linked_change_id] = inc

    # Compute per-app prior incident stats (rolling from historical records)
    app_incident_counts: dict = {}
    app_mttr_totals: dict = {}
    for inc in db.query(Incident).all():
        app_incident_counts[inc.app_id] = app_incident_counts.get(inc.app_id, 0) + 1
        app_mttr_totals[inc.app_id] = app_mttr_totals.get(inc.app_id, 0) + (inc.mttr_minutes or 0)

    rows = []
    for t in tickets:
        app = app_map.get(t.app_id)
        if not app:
            continue
        prior_count = app_incident_counts.get(t.app_id, 0)
        prior_mttr = (app_mttr_totals.get(t.app_id, 0) / max(prior_count, 1)) if prior_count > 0 else 0.0

        change_dict = {
            "emergency_change": t.emergency_change,
            "infra_change": t.infra_change,
            "db_change": t.db_change,
            "schema_change": t.schema_change,
            "vendor_dependency": t.vendor_dependency,
            "release_size": t.release_size,
            "test_coverage_score": t.test_coverage_score,
            "observability_ready": t.observability_ready,
            "deployment_window": t.deployment_window,
        }
        app_dict = {
            "criticality": app.criticality,
            "operational_maturity": app.operational_maturity,
            "observability_score": app.observability_score,
            "support_maturity": app.support_maturity,
            "deployment_frequency": app.deployment_frequency,
            "vendor_dependency_score": app.vendor_dependency_score,
            "shared_infrastructure": app.shared_infrastructure,
        }
        features = extract_features_from_dict(change_dict, app_dict, prior_count, prior_mttr)

        inc = incident_map.get(t.change_id)
        label = inc.root_cause_category if inc else "NO_INCIDENT"
        if label not in RCA_CLASSES:
            label = "NO_INCIDENT"

        row = dict(zip(FEATURE_NAMES, features.tolist()))
        row["label"] = label
        rows.append(row)

    if not rows:
        return None

    df = pd.DataFrame(rows)
    return df


def train_initial_model(db) -> None:
    """Train XGBoost classifier on all available historical data."""
    df = build_training_dataset(db)
    if df is None or len(df) < 50:
        logger.warning("Insufficient data to train model (%d rows).", 0 if df is None else len(df))
        return

    label_map = {c: i for i, c in enumerate(RCA_CLASSES)}
    X = df[FEATURE_NAMES].values
    y = df["label"].map(label_map).values

    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42, stratify=y)

    model = xgb.XGBClassifier(
        n_estimators=200,
        max_depth=6,
        learning_rate=0.1,
        subsample=0.8,
        colsample_bytree=0.8,
        use_label_encoder=False,
        eval_metric="mlogloss",
        random_state=42,
        n_jobs=-1,
    )
    model.fit(X_train, y_train, eval_set=[(X_test, y_test)], verbose=False)

    y_pred = model.predict(X_test)
    acc = accuracy_score(y_test, y_pred)
    prec = precision_score(y_test, y_pred, average="weighted", zero_division=0)
    rec = recall_score(y_test, y_pred, average="weighted", zero_division=0)
    f1 = f1_score(y_test, y_pred, average="weighted", zero_division=0)

    version = f"v{datetime.utcnow().strftime('%Y%m%d%H%M%S')}"
    save_model(model, version)

    # Get top features from model importances
    importances = model.feature_importances_
    top_features = sorted(zip(FEATURE_NAMES, importances), key=lambda x: x[1], reverse=True)[:5]
    top_json = json.dumps([{"feature": f, "importance": round(float(v), 4)} for f, v in top_features])

    from app.models.models import ModelTrainingHistory
    history = ModelTrainingHistory(
        training_id=str(uuid.uuid4()),
        model_version=version,
        training_accuracy=round(acc, 4),
        precision_score=round(prec, 4),
        recall_score=round(rec, 4),
        f1_score=round(f1, 4),
        shap_top_features=top_json,
        created_at=datetime.utcnow(),
    )
    db.add(history)
    db.commit()

    logger.info(
        "Model %s trained — acc=%.3f prec=%.3f rec=%.3f f1=%.3f (n=%d)",
        version, acc, prec, rec, f1, len(df),
    )


def ensure_model_exists(db) -> None:
    """Train a model if none exists on disk."""
    if get_model() is None:
        logger.info("No model found — training from existing data.")
        train_initial_model(db)


def retrain_model(db) -> None:
    """Periodic retraining using all available data."""
    logger.info("Retraining model with latest outcome data…")
    train_initial_model(db)
