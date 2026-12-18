"""
Loads the Joblib-persisted Scikit-learn model and generates reproducible,
explainable Top-5 career recommendations separating calibrated model confidence
from deterministic skill-weighted role-match scores.
"""

import json
import os
import threading
import joblib
import pandas as pd

from app.ml.catalog import CAREER_ROLES_CATALOG, ROLE_BY_TITLE
from app.ml.train_model import build_feature_row, train_and_save_model
from app.utils.validators import normalize_cgpa_to_10

_MODEL_LOCK = threading.Lock()
_CACHED_ARTIFACT = None


def get_model_artifact(model_path: str | None = None) -> dict:
    global _CACHED_ARTIFACT
    if _CACHED_ARTIFACT is not None:
        return _CACHED_ARTIFACT

    with _MODEL_LOCK:
        if _CACHED_ARTIFACT is not None:
            return _CACHED_ARTIFACT

        if model_path is None:
            model_path = os.path.join(os.path.dirname(__file__), "artifacts", "career_model.joblib")

        tmp_model_path = "/tmp/career_model.joblib"

        if os.path.exists(model_path):
            try:
                _CACHED_ARTIFACT = joblib.load(model_path)
                return _CACHED_ARTIFACT
            except Exception:
                pass

        if os.path.exists(tmp_model_path):
            try:
                _CACHED_ARTIFACT = joblib.load(tmp_model_path)
                return _CACHED_ARTIFACT
            except Exception:
                pass

        target_dir = "/tmp" if os.environ.get("VERCEL") else os.path.dirname(model_path)
        train_and_save_model(target_dir)
        load_path = os.path.join(target_dir, "career_model.joblib")
        _CACHED_ARTIFACT = joblib.load(load_path)
        return _CACHED_ARTIFACT


def get_model_metadata(metadata_path: str | None = None) -> dict:
    if metadata_path is None:
        metadata_path = os.path.join(os.path.dirname(__file__), "artifacts", "model_metadata.json")
    if not os.path.exists(metadata_path):
        return train_and_save_model(os.path.dirname(metadata_path))
    with open(metadata_path, "r", encoding="utf-8") as f:
        return json.load(f)


def _compute_role_match_score(
    role: dict,
    lower_skills: dict[str, int],
    lower_soft: dict[str, int],
    cgpa_10: float,
    projects: list[dict],
    internships: list[dict],
    certifications: list[dict],
    lower_interests: set[str],
) -> tuple[float, list[str], list[str], list[str], str]:
    """
    Computes an explainable skill-weighted role match percentage (0-100)
    independent of classifier probability calibration.
    """
    req_skills = role["required_technical_skills"]
    total_weight = sum(r["weight"] for r in req_skills) or 1.0

    weighted_skill_sum = 0.0
    existing_skills = []
    missing_skills = []
    required_skill_names = []
    strong_matches = []

    for req in req_skills:
        s_name = req["name"]
        required_skill_names.append(s_name)
        target = float(req.get("target_proficiency", 4))
        w = float(req["weight"])
        prof = lower_skills.get(s_name.lower(), 0)

        if prof >= 2:
            existing_skills.append(s_name)
            if prof >= 4:
                strong_matches.append(s_name)
        else:
            missing_skills.append(s_name)

        # Ratio capped at 1.05 so mastery adds slight edge without masking missing skills
        ratio = min(1.05, prof / target) if target > 0 else 0.0
        weighted_skill_sum += w * ratio

    tech_component = min(100.0, (weighted_skill_sum / total_weight) * 100.0)

    # Soft skills alignment (0-100)
    req_soft = role.get("required_soft_skills", [])
    if req_soft:
        soft_vals = [min(5, lower_soft.get(s.lower(), 3)) / 5.0 for s in req_soft]
        soft_component = (sum(soft_vals) / len(soft_vals)) * 100.0
    else:
        soft_component = 65.0

    # Domain project & internship alignment (0-100)
    keywords = set(role.get("internship_keywords", []))
    req_lower = {s.lower() for s in required_skill_names}

    proj_align = 0.0
    if projects:
        matched_proj = 0
        for p in projects:
            techs = {str(t).strip().lower() for t in (p.get("technologies") or [])}
            title_desc = f"{p.get('title', '')} {p.get('description', '')}".lower()
            if techs & req_lower or any(k in title_desc for k in keywords):
                matched_proj += 1
        proj_align = min(100.0, (matched_proj * 40.0) + min(20.0, len(projects) * 8.0))

    intern_align = 0.0
    valid_interns = [i for i in (internships or []) if i.get("has_experience", True) and i.get("company_name")]
    if valid_interns:
        domain_hit = any(
            any(k in str(i.get("domain", "")).lower() for k in keywords) for i in valid_interns
        )
        intern_align = 100.0 if domain_hit else 55.0

    exp_component = (0.60 * proj_align) + (0.40 * intern_align)

    # Academic & certification component (0-100)
    cert_pts = min(100.0, len([c for c in (certifications or []) if c.get("title")]) * 35.0)
    acad_component = (0.65 * (cgpa_10 * 10.0)) + (0.35 * cert_pts)

    # Combine deterministic components
    match_pct = (
        0.72 * tech_component
        + 0.12 * exp_component
        + 0.10 * soft_component
        + 0.06 * acad_component
    )

    # Small transparent alignment bonus (max +3.5 pts) when role matches explicit student interest
    interest_aligned = role["title"].lower() in lower_interests or role["slug"] in lower_interests
    if interest_aligned:
        match_pct = min(99.0, match_pct + 3.0)

    match_pct = round(max(5.0, min(99.0, match_pct)), 1)

    # Build explainable rationale
    parts = []
    if strong_matches:
        parts.append(f"Strong proficiency in {', '.join(strong_matches[:3])}")
    elif existing_skills:
        parts.append(f"Foundational overlap in {', '.join(existing_skills[:3])}")
    else:
        parts.append("Emerging technical baseline for this track")

    if missing_skills:
        parts.append(f"key gaps to close: {', '.join(missing_skills[:3])}")
    else:
        parts.append("all core technical competencies met")

    if intern_align >= 95.0:
        parts.append("relevant internship experience reinforces fit")
    elif proj_align >= 40.0:
        parts.append("project portfolio demonstrates practical application")

    if interest_aligned:
        parts.append("aligns with your stated career interest")

    explanation = "; ".join(parts).capitalize() + "."
    return match_pct, required_skill_names, existing_skills, missing_skills, explanation


def predict_careers(
    skills_list: list[dict],
    soft_skills_list: list[dict],
    cgpa: float,
    current_year: int,
    projects: list[dict],
    internships: list[dict],
    certifications: list[dict],
    career_interests: list[str],
    top_n: int = 5,
    model_path: str | None = None,
) -> dict:
    """
    Runs the calibrated Scikit-learn classifier and explainable skill-weighted scorer.
    Returns top_n predictions + all 12 role compatibility scores.
    """
    artifact = get_model_artifact(model_path)
    model = artifact["model"]
    feature_columns = artifact["feature_columns"]
    class_names = artifact["class_names"]

    skill_map = {s["name"]: int(s.get("proficiency", 0)) for s in (skills_list or []) if s.get("name")}
    soft_map = {ss["name"]: int(ss.get("rating", 3)) for ss in (soft_skills_list or []) if ss.get("name")}
    cgpa_10 = normalize_cgpa_to_10(float(cgpa or 7.0))

    feature_row = build_feature_row(
        skill_map=skill_map,
        soft_skill_map=soft_map,
        cgpa_10=cgpa_10,
        current_year=current_year,
        projects=projects or [],
        internships=internships or [],
        certifications=certifications or [],
        career_interests=career_interests or [],
    )
    X_input = pd.DataFrame([feature_row], columns=feature_columns)

    # Calibrated multi-class probabilities summing to 100% across the 12 roles
    probas = model.predict_proba(X_input)[0]
    confidence_by_role = {
        role_name: round(float(prob) * 100.0, 1)
        for role_name, prob in zip(class_names, probas)
    }

    lower_skills = {k.lower(): max(0, min(5, int(v))) for k, v in skill_map.items()}
    lower_soft = {k.lower(): max(1, min(5, int(v))) for k, v in soft_map.items()}
    lower_interests = {str(i).strip().lower() for i in (career_interests or [])}

    all_role_results = []
    for role in CAREER_ROLES_CATALOG:
        title = role["title"]
        confidence = confidence_by_role.get(title, 0.0)
        match_pct, req_names, existing, missing, explanation = _compute_role_match_score(
            role=role,
            lower_skills=lower_skills,
            lower_soft=lower_soft,
            cgpa_10=cgpa_10,
            projects=projects or [],
            internships=internships or [],
            certifications=certifications or [],
            lower_interests=lower_interests,
        )

        # Combined ranking score blends deterministic skill match with calibrated ML probability
        composite_rank_score = (0.68 * match_pct) + (0.32 * min(100.0, confidence * 2.2))

        all_role_results.append(
            {
                "role_title": title,
                "slug": role["slug"],
                "match_percentage": match_pct,
                "prediction_confidence": confidence,
                "required_skills": req_names,
                "existing_skills": existing,
                "missing_skills": missing,
                "explanation": explanation,
                "_rank_score": composite_rank_score,
            }
        )

    all_role_results.sort(key=lambda r: (r["_rank_score"], r["match_percentage"], r["prediction_confidence"]), reverse=True)

    for idx, item in enumerate(all_role_results, start=1):
        item["rank"] = idx
        item.pop("_rank_score", None)

    return {
        "top_predictions": all_role_results[:top_n],
        "all_roles": all_role_results,
        "model_info": {
            "model_name": artifact.get("model_name"),
            "metrics": artifact.get("metrics"),
        },
    }
