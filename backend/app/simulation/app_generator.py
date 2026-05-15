import random
import uuid
from datetime import datetime, timedelta
from typing import List, Dict, Any

ENTERPRISE_APPS = [
    {"name": "Customer Portal", "tier": "tier1", "unit": "Digital", "profile": "critical_stable"},
    {"name": "Payment Processing Engine", "tier": "tier1", "unit": "Finance", "profile": "critical_complex"},
    {"name": "Order Management System", "tier": "tier1", "unit": "Commerce", "profile": "critical_complex"},
    {"name": "Identity & Access Management", "tier": "tier1", "unit": "Security", "profile": "critical_stable"},
    {"name": "ERP Core", "tier": "tier1", "unit": "Operations", "profile": "legacy_complex"},
    {"name": "Data Warehouse ETL", "tier": "tier2", "unit": "Analytics", "profile": "stable_mature"},
    {"name": "CRM Platform", "tier": "tier2", "unit": "Sales", "profile": "vendor_heavy"},
    {"name": "Inventory Management", "tier": "tier2", "unit": "Logistics", "profile": "moderate_stable"},
    {"name": "HR Management System", "tier": "tier2", "unit": "HR", "profile": "vendor_heavy"},
    {"name": "Reporting & Analytics", "tier": "tier2", "unit": "Analytics", "profile": "stable_mature"},
    {"name": "API Gateway", "tier": "tier1", "unit": "Platform", "profile": "critical_stable"},
    {"name": "Notification Service", "tier": "tier2", "unit": "Platform", "profile": "moderate_stable"},
    {"name": "Document Management", "tier": "tier3", "unit": "Operations", "profile": "low_risk"},
    {"name": "Internal Wiki", "tier": "tier3", "unit": "IT", "profile": "low_risk"},
    {"name": "Legacy Billing System", "tier": "tier2", "unit": "Finance", "profile": "legacy_unstable"},
    {"name": "Mobile App Backend", "tier": "tier1", "unit": "Digital", "profile": "critical_complex"},
    {"name": "Fraud Detection Engine", "tier": "tier1", "unit": "Risk", "profile": "critical_stable"},
    {"name": "Vendor Integration Hub", "tier": "tier2", "unit": "Procurement", "profile": "vendor_heavy"},
    {"name": "Infrastructure Monitoring", "tier": "tier2", "unit": "IT Ops", "profile": "moderate_stable"},
    {"name": "Customer Data Platform", "tier": "tier2", "unit": "Marketing", "profile": "moderate_stable"},
    {"name": "Supply Chain Platform", "tier": "tier2", "unit": "Logistics", "profile": "vendor_heavy"},
    {"name": "Compliance Engine", "tier": "tier1", "unit": "Risk", "profile": "critical_stable"},
    {"name": "DevOps Toolchain", "tier": "tier3", "unit": "Engineering", "profile": "low_risk"},
    {"name": "Legacy CRM Module", "tier": "tier3", "unit": "Sales", "profile": "legacy_unstable"},
    {"name": "Message Queue Service", "tier": "tier1", "unit": "Platform", "profile": "critical_stable"},
]

APP_PROFILES = {
    "critical_stable": {
        "criticality": (4, 5), "operational_maturity": (4, 5), "observability_score": (4, 5),
        "support_maturity": (4, 5), "deployment_frequency": (3, 5), "vendor_dependency_score": (1, 2),
        "shared_infrastructure": 0.3,
    },
    "critical_complex": {
        "criticality": (4, 5), "operational_maturity": (2, 4), "observability_score": (3, 4),
        "support_maturity": (3, 4), "deployment_frequency": (2, 4), "vendor_dependency_score": (2, 4),
        "shared_infrastructure": 0.6,
    },
    "legacy_complex": {
        "criticality": (4, 5), "operational_maturity": (1, 2), "observability_score": (1, 2),
        "support_maturity": (2, 3), "deployment_frequency": (1, 2), "vendor_dependency_score": (3, 5),
        "shared_infrastructure": 0.8,
    },
    "legacy_unstable": {
        "criticality": (3, 4), "operational_maturity": (1, 2), "observability_score": (1, 2),
        "support_maturity": (1, 2), "deployment_frequency": (1, 2), "vendor_dependency_score": (3, 5),
        "shared_infrastructure": 0.7,
    },
    "stable_mature": {
        "criticality": (2, 3), "operational_maturity": (4, 5), "observability_score": (4, 5),
        "support_maturity": (4, 5), "deployment_frequency": (3, 5), "vendor_dependency_score": (1, 2),
        "shared_infrastructure": 0.2,
    },
    "vendor_heavy": {
        "criticality": (3, 4), "operational_maturity": (2, 3), "observability_score": (2, 3),
        "support_maturity": (2, 3), "deployment_frequency": (1, 3), "vendor_dependency_score": (4, 5),
        "shared_infrastructure": 0.5,
    },
    "moderate_stable": {
        "criticality": (2, 3), "operational_maturity": (3, 4), "observability_score": (3, 4),
        "support_maturity": (3, 4), "deployment_frequency": (2, 4), "vendor_dependency_score": (2, 3),
        "shared_infrastructure": 0.3,
    },
    "low_risk": {
        "criticality": (1, 2), "operational_maturity": (3, 5), "observability_score": (3, 5),
        "support_maturity": (3, 5), "deployment_frequency": (2, 5), "vendor_dependency_score": (1, 2),
        "shared_infrastructure": 0.1,
    },
}


def generate_applications() -> List[Dict[str, Any]]:
    apps = []
    for app_def in ENTERPRISE_APPS:
        profile = APP_PROFILES[app_def["profile"]]
        app = {
            "app_id": str(uuid.uuid4()),
            "app_name": app_def["name"],
            "business_unit": app_def["unit"],
            "app_tier": app_def["tier"],
            "criticality": random.randint(*profile["criticality"]),
            "operational_maturity": random.randint(*profile["operational_maturity"]),
            "observability_score": random.randint(*profile["observability_score"]),
            "support_maturity": random.randint(*profile["support_maturity"]),
            "deployment_frequency": random.randint(*profile["deployment_frequency"]),
            "vendor_dependency_score": random.randint(*profile["vendor_dependency_score"]),
            "shared_infrastructure": random.random() < profile["shared_infrastructure"],
            "created_at": datetime.utcnow() - timedelta(days=random.randint(365, 1825)),
        }
        apps.append(app)
    return apps
