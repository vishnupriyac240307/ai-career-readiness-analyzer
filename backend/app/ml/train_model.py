"""
Structured synthetic training dataset generator & Scikit-learn career prediction trainer.
Trains a calibrated multi-class pipeline across 12 technology career roles, evaluates metrics,
and exports Joblib model artifacts for the Flask inference engine.
"""

import json
import os
import joblib
import numpy as np
import pandas as pd
from sklearn.calibration import CalibratedClassifierCV
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    f1_score,
    log_loss,
    top_k_accuracy_score,
)
from sklearn.model_selection import StratifiedKFold, train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

from app.ml.catalog import (
    CANONICAL_SKILL_NAMES,
    CAREER_ROLES_CATALOG,
    ROLE_TITLES,
    SOFT_SKILLS_LIST,
)

DOMAIN_INDEX_GROUPS = {
    "score_analytics_bi": ["Excel", "SQL", "Power BI", "Tableau", "Pandas", "Statistics", "Data Storytelling"],
    "score_ai_ml": ["Python", "Machine Learning", "Deep Learning", "NLP", "Scikit-learn", "TensorFlow / PyTorch", "MLOps"],
    "score_data_eng": ["Python", "SQL", "ETL Pipelines", "Apache Spark", "PostgreSQL", "Data Modeling"],
    "score_frontend": ["JavaScript", "TypeScript", "React", "HTML", "CSS"],
    "score_backend": ["Python", "Java", "Node.js", "Flask", "Spring Boot", "REST APIs", "SQL", "PostgreSQL"],
    "score_cloud_devops": ["AWS", "Azure", "Docker", "Kubernetes", "Linux", "CI/CD", "Git"],
    "score_security": ["Network Security", "Penetration Testing", "SIEM", "Linux", "Python"],
    "score_business": ["Excel", "SQL", "Power BI", "Data Storytelling", "Agile & Scrum"],
}


def get_feature_columns() -> list[str]:
    skill_cols = [f"skill_{s}" for s in CANONICAL_SKILL_NAMES]
    soft_cols = [f"soft_{s}" for s in SOFT_SKILLS_LIST]
    meta_cols = [
        "cgpa_norm",
        "current_year_norm",
        "project_count_norm",
        "avg_project_complexity",
        "internship_months_norm",
        "cert_count_norm",
    ]
    domain_cols = list(DOMAIN_INDEX_GROUPS.keys())
    interest_cols = [f"interest_{role['slug']}" for role in CAREER_ROLES_CATALOG]
    return skill_cols + soft_cols + meta_cols + domain_cols + interest_cols


def build_feature_row(
    skill_map: dict[str, int],
    soft_skill_map: dict[str, int],
    cgpa_10: float,
    current_year: int,
    projects: list[dict],
    internships: list[dict],
    certifications: list[dict],
    career_interests: list[str],
) -> dict[str, float]:
    """Converts normalized student assessment inputs into the exact ML feature dictionary."""
    lower_skills = {k.lower(): max(0, min(5, int(v))) for k, v in skill_map.items()}
    lower_soft = {k.lower(): max(0, min(5, int(v))) for k, v in soft_skill_map.items()}
    lower_interests = {str(i).strip().lower() for i in (career_interests or [])}

    row: dict[str, float] = {}

    for skill in CANONICAL_SKILL_NAMES:
        row[f"skill_{skill}"] = lower_skills.get(skill.lower(), 0) / 5.0

    for ss in SOFT_SKILLS_LIST:
        row[f"soft_{ss}"] = lower_soft.get(ss.lower(), 3) / 5.0

    row["cgpa_norm"] = max(0.0, min(10.0, float(cgpa_10 or 7.0))) / 10.0
    row["current_year_norm"] = max(1, min(4, int(current_year or 3))) / 4.0

    proj_count = len(projects or [])
    row["project_count_norm"] = min(5, proj_count) / 5.0
    complexity_map = {"Beginner": 0.35, "Intermediate": 0.70, "Advanced": 1.0}
    if proj_count > 0:
        row["avg_project_complexity"] = sum(
            complexity_map.get(p.get("complexity", "Intermediate"), 0.7) for p in projects
        ) / proj_count
    else:
        row["avg_project_complexity"] = 0.0

    valid_internships = [i for i in (internships or []) if i.get("has_experience", True) and i.get("company_name")]
    total_months = sum(float(i.get("duration_months", 1.0) or 1.0) for i in valid_internships)
    row["internship_months_norm"] = min(12.0, total_months) / 12.0

    cert_count = len([c for c in (certifications or []) if c.get("title")])
    row["cert_count_norm"] = min(5, cert_count) / 5.0

    for group_name, group_skills in DOMAIN_INDEX_GROUPS.items():
        vals = [lower_skills.get(s.lower(), 0) / 5.0 for s in group_skills]
        row[group_name] = float(sum(vals) / len(vals)) if vals else 0.0

    for role in CAREER_ROLES_CATALOG:
        is_selected = 1.0 if (role["title"].lower() in lower_interests or role["slug"] in lower_interests) else 0.0
        row[f"interest_{role['slug']}"] = is_selected

    return row


def generate_synthetic_dataset(samples_per_role: int = 320, seed: int = 42) -> tuple[pd.DataFrame, pd.Series]:
    """Generates a realistic synthetic dataset of student profiles across all 12 roles."""
    rng = np.random.default_rng(seed)
    rows = []
    labels = []

    adjacent_skills_by_role = {
        "Data Analyst": ["Git", "Tableau", "PostgreSQL", "Data Modeling"],
        "Data Scientist": ["Git", "Docker", "PostgreSQL", "Power BI", "TensorFlow / PyTorch"],
        "Data Engineer": ["Git", "Linux", "CI/CD", "Pandas", "MongoDB"],
        "AI/ML Engineer": ["Git", "REST APIs", "Flask", "AWS", "Linux"],
        "Python Developer": ["Linux", "HTML", "CSS", "SQLite", "MongoDB"],
        "Java Developer": ["PostgreSQL", "HTML", "JavaScript", "CI/CD", "Agile & Scrum"],
        "Full Stack Developer": ["TypeScript", "PostgreSQL", "Docker", "AWS", "Flask"],
        "Frontend Developer": ["Node.js", "GitHub", "Figma", "CSS", "HTML"],
        "Backend Developer": ["MongoDB", "Redis", "Linux", "CI/CD", "TypeScript"],
        "Cloud Engineer": ["PostgreSQL", "REST APIs", "GitHub", "Network Security"],
        "Cybersecurity Analyst": ["Git", "Docker", "REST APIs", "Networking"],
        "Business Analyst": ["Pandas", "Statistics", "Git", "PostgreSQL"],
    }

    for role in CAREER_ROLES_CATALOG:
        role_title = role["title"]
        req_skills = role["required_technical_skills"]
        req_soft = set(role["required_soft_skills"])
        adjacent = adjacent_skills_by_role.get(role_title, [])

        for _ in range(samples_per_role):
            # Student tier: developing, intermediate, strong
            tier = rng.choice(["developing", "intermediate", "strong"], p=[0.28, 0.44, 0.28])
            skill_map: dict[str, int] = {}

            for req in req_skills:
                s_name = req["name"]
                w = req["weight"]
                if tier == "strong":
                    base = 4 if w < 0.16 else 5
                    prof = int(np.clip(base + rng.integers(-1, 2), 2, 5))
                elif tier == "intermediate":
                    base = 3 if w < 0.16 else 4
                    prof = int(np.clip(base + rng.integers(-1, 2), 1, 5))
                else:
                    base = 2 if w < 0.16 else 3
                    prof = int(np.clip(base + rng.integers(-1, 2), 1, 4))

                # Realistic occasional missing skill (even core skills sometimes missing for developing students)
                drop_prob = 0.28 if (w <= 0.12 or tier == "developing") else 0.08
                if rng.random() < drop_prob:
                    prof = 0
                skill_map[s_name] = prof

            # Add realistic adjacent and hybrid cross-domain skills so multi-role probabilities are well-calibrated
            for adj in adjacent:
                if adj in CANONICAL_SKILL_NAMES and adj not in skill_map and rng.random() < 0.60:
                    skill_map[adj] = int(rng.integers(2, 5))
            for other_skill in rng.choice(CANONICAL_SKILL_NAMES, size=int(rng.integers(3, 8)), replace=False):
                if other_skill not in skill_map:
                    skill_map[str(other_skill)] = int(rng.integers(1, 5))

            soft_map = {}
            for ss in SOFT_SKILLS_LIST:
                if ss in req_soft:
                    soft_map[ss] = int(rng.integers(3, 6)) if tier != "developing" else int(rng.integers(2, 5))
                else:
                    soft_map[ss] = int(rng.integers(2, 5))

            cgpa = float(np.clip(rng.normal(7.9 if tier != "developing" else 7.1, 0.85), 5.2, 9.9))
            current_year = int(rng.choice([2, 3, 4], p=[0.2, 0.45, 0.35]))

            n_proj = int(rng.integers(1, 5)) if tier != "developing" else int(rng.integers(0, 3))
            projects = [
                {"complexity": str(rng.choice(["Beginner", "Intermediate", "Advanced"], p=[0.2, 0.5, 0.3]))}
                for _ in range(n_proj)
            ]

            has_intern = rng.random() < (0.65 if tier == "strong" else 0.35 if tier == "intermediate" else 0.15)
            internships = (
                [{"has_experience": True, "company_name": "TechCorp", "duration_months": float(rng.choice([2, 3, 6]))}]
                if has_intern
                else []
            )

            n_certs = int(rng.integers(0, 4)) if tier != "developing" else int(rng.integers(0, 2))
            certifications = [{"title": f"Cert {i}"} for i in range(n_certs)]

            # Career interests: 65% include target role, plus 1-3 plausible alternate interests
            interests = []
            if rng.random() < 0.65:
                interests.append(role_title)
            extra_roles = rng.choice(ROLE_TITLES, size=int(rng.integers(1, 4)), replace=False)
            for er in extra_roles:
                if str(er) not in interests:
                    interests.append(str(er))

            row = build_feature_row(
                skill_map=skill_map,
                soft_skill_map=soft_map,
                cgpa_10=cgpa,
                current_year=current_year,
                projects=projects,
                internships=internships,
                certifications=certifications,
                career_interests=interests,
            )
            rows.append(row)
            labels.append(role_title)

    feature_cols = get_feature_columns()
    X = pd.DataFrame(rows, columns=feature_cols)
    y = pd.Series(labels, name="career_role")
    return X, y


def train_and_save_model(output_dir: str | None = None) -> dict:
    """Trains candidate calibrated Scikit-learn models, evaluates them, and persists the best artifact."""
    if output_dir is None:
        output_dir = os.path.join(os.path.dirname(__file__), "artifacts")
    os.makedirs(output_dir, exist_ok=True)

    X, y = generate_synthetic_dataset(samples_per_role=320, seed=42)
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.20, random_state=42, stratify=y
    )

    cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)

    candidates = {
        "calibrated_logistic_regression": Pipeline(
            [
                ("scaler", StandardScaler()),
                (
                    "clf",
                    CalibratedClassifierCV(
                        estimator=LogisticRegression(max_iter=1500, C=1.2),
                        method="sigmoid",
                        cv=cv,
                    ),
                ),
            ]
        ),
        "calibrated_random_forest": Pipeline(
            [
                ("scaler", StandardScaler()),
                (
                    "clf",
                    CalibratedClassifierCV(
                        estimator=RandomForestClassifier(
                            n_estimators=220, max_depth=14, min_samples_leaf=2, random_state=42, n_jobs=-1
                        ),
                        method="isotonic",
                        cv=cv,
                    ),
                ),
            ]
        ),
    }

    best_name = None
    best_model = None
    best_metrics = None
    comparison = {}

    for name, pipeline in candidates.items():
        pipeline.fit(X_train, y_train)
        y_pred = pipeline.predict(X_test)
        y_proba = pipeline.predict_proba(X_test)
        classes = list(pipeline.classes_)

        acc = float(accuracy_score(y_test, y_pred))
        macro_f1 = float(f1_score(y_test, y_pred, average="macro"))
        weighted_f1 = float(f1_score(y_test, y_pred, average="weighted"))
        top3_acc = float(top_k_accuracy_score(y_test, y_proba, k=3, labels=classes))
        top5_acc = float(top_k_accuracy_score(y_test, y_proba, k=5, labels=classes))
        ll = float(log_loss(y_test, y_proba, labels=classes))

        metrics = {
            "accuracy": round(acc, 4),
            "macro_f1": round(macro_f1, 4),
            "weighted_f1": round(weighted_f1, 4),
            "top_3_accuracy": round(top3_acc, 4),
            "top_5_accuracy": round(top5_acc, 4),
            "log_loss": round(ll, 4),
        }
        comparison[name] = metrics

        if best_metrics is None or (macro_f1 > best_metrics["macro_f1"] and ll <= best_metrics["log_loss"] + 0.15):
            best_name = name
            best_model = pipeline
            best_metrics = metrics

    report = classification_report(
        y_test, best_model.predict(X_test), output_dict=True, zero_division=0
    )

    artifact = {
        "model": best_model,
        "model_name": best_name,
        "feature_columns": list(X.columns),
        "class_names": list(best_model.classes_),
        "metrics": best_metrics,
        "dataset_info": {
            "total_samples": int(len(X)),
            "train_samples": int(len(X_train)),
            "test_samples": int(len(X_test)),
            "num_features": int(X.shape[1]),
            "num_classes": int(len(ROLE_TITLES)),
        },
    }

    model_path = os.path.join(output_dir, "career_model.joblib")
    metadata_path = os.path.join(output_dir, "model_metadata.json")

    joblib.dump(artifact, model_path, compress=3)

    metadata_json = {
        "selected_model": best_name,
        "metrics": best_metrics,
        "candidate_comparison": comparison,
        "dataset_info": artifact["dataset_info"],
        "class_names": artifact["class_names"],
        "per_class_f1": {
            role: round(report[role]["f1-score"], 4)
            for role in artifact["class_names"]
            if role in report
        },
    }
    with open(metadata_path, "w", encoding="utf-8") as f:
        json.dump(metadata_json, f, indent=2)

    return metadata_json


if __name__ == "__main__":
    summary = train_and_save_model()
    print(json.dumps(summary, indent=2))
