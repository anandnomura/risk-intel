from typing import List, Dict


CAB_QUESTION_RULES = [
    {
        "condition": lambda c: c.get("rollback_plan", "").startswith("No formal"),
        "question": "No rollback plan is documented — how quickly can the service be restored if deployment fails?",
    },
    {
        "condition": lambda c: c.get("schema_change", False),
        "question": "A database schema migration is included — has the rollback script been validated against a production-like dataset?",
    },
    {
        "condition": lambda c: c.get("emergency_change", False),
        "question": "This is an emergency change — what testing was performed and who approved bypassing standard gates?",
    },
    {
        "condition": lambda c: c.get("test_coverage_score", 1.0) < 0.4,
        "question": f"Test coverage is below 40% — what is the risk acceptance strategy for untested code paths?",
    },
    {
        "condition": lambda c: c.get("vendor_dependency", False),
        "question": "A vendor dependency is involved — has the vendor been notified and do we have a support SLA in place?",
    },
    {
        "condition": lambda c: c.get("infra_change", False) and not c.get("observability_ready", True),
        "question": "Infrastructure change is not marked observability-ready — how will the team detect anomalies post-deployment?",
    },
    {
        "condition": lambda c: c.get("deployment_window", "").startswith("Friday"),
        "question": "This is scheduled for a Friday deployment — is the on-call team available for the full weekend if issues arise?",
    },
    {
        "condition": lambda c: c.get("deployment_window", "").startswith("Weekend"),
        "question": "Weekend deployment detected — confirm that escalation paths and approvals are available outside business hours.",
    },
    {
        "condition": lambda c: c.get("release_size", 0) >= 8,
        "question": "Large release scope (size ≥ 8) — has a phased rollout been considered to limit blast radius?",
    },
    {
        "condition": lambda c: c.get("shared_infrastructure", False) and c.get("infra_change", False),
        "question": "This change affects shared infrastructure — have downstream teams been notified of the potential impact?",
    },
    {
        "condition": lambda c: c.get("db_change", False) and not c.get("schema_change", False),
        "question": "A database change is planned — has performance impact been assessed on production data volumes?",
    },
]

DEFAULT_QUESTIONS = [
    "What is the communication plan to notify stakeholders if this change causes an outage?",
    "Has the implementation plan been reviewed by a second team member?",
    "Are monitoring alerts configured and active for the systems being changed?",
]


def generate_cab_questions(change: Dict, shap_factors: List[str] = None, risk_category: str = "LOW") -> List[str]:
    """Generate dynamic CAB intelligence questions based on change attributes and SHAP factors."""
    questions = []

    for rule in CAB_QUESTION_RULES:
        try:
            if rule["condition"](change):
                questions.append(rule["question"])
        except Exception:
            pass

    # Always include at least 2 default questions for HIGH risk
    if risk_category == "HIGH" and len(questions) < 3:
        questions.extend(DEFAULT_QUESTIONS[: max(0, 3 - len(questions))])

    # Deduplicate
    seen = set()
    unique = []
    for q in questions:
        if q not in seen:
            seen.add(q)
            unique.append(q)

    return unique[:8]  # Cap at 8 questions
