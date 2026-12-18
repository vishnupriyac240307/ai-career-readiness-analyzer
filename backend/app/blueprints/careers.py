from flask import Blueprint, g, jsonify, request
from app.extensions import db
from app.ml.predictor import get_model_metadata, predict_careers
from app.models import CareerAssessment, CareerPrediction, CareerRole
from app.utils.auth_utils import token_required

careers_bp = Blueprint("careers", __name__)


@careers_bp.route("/api/predict", methods=["POST"])
@token_required
def run_prediction():
    user = g.current_user
    data = request.get_json(silent=True) or {}

    if data.get("skills") is not None:
        skills_list = data.get("skills") or []
        soft_skills_list = data.get("soft_skills") or []
        cgpa = float(data.get("cgpa", 7.5))
        current_year = int(data.get("current_year", 3))
        projects = data.get("projects") or []
        internships = data.get("internships") or []
        certifications = data.get("certifications") or []
        career_interests = data.get("career_interests") or []
        assessment = None
    else:
        assessment_id = data.get("assessment_id")
        if assessment_id:
            assessment = CareerAssessment.query.filter_by(id=assessment_id, user_id=user.id).first()
        else:
            assessment = (
                CareerAssessment.query.filter_by(user_id=user.id, status="completed")
                .order_by(CareerAssessment.created_at.desc())
                .first()
            )
        if not assessment:
            return jsonify({"error": "No completed assessment found. Complete an assessment or pass profile payload."}), 404

        skills_list = [s.to_dict() for s in assessment.student_skills]
        soft_skills_list = [ss.to_dict() for ss in assessment.soft_skills]
        cgpa = assessment.cgpa
        current_year = assessment.current_year
        projects = [p.to_dict() for p in assessment.projects]
        internships = [i.to_dict() for i in assessment.internships]
        certifications = [c.to_dict() for c in assessment.certifications]
        career_interests = assessment.career_interests or []

    result = predict_careers(
        skills_list=skills_list,
        soft_skills_list=soft_skills_list,
        cgpa=cgpa,
        current_year=current_year,
        projects=projects,
        internships=internships,
        certifications=certifications,
        career_interests=career_interests,
        top_n=5,
    )

    if assessment:
        CareerPrediction.query.filter_by(assessment_id=assessment.id).delete()
        role_lookup = {r.title: r.id for r in CareerRole.query.all()}
        for pred in result["top_predictions"]:
            db.session.add(
                CareerPrediction(
                    assessment_id=assessment.id,
                    user_id=user.id,
                    career_role_id=role_lookup.get(pred["role_title"]),
                    role_title=pred["role_title"],
                    rank=pred["rank"],
                    match_percentage=pred["match_percentage"],
                    prediction_confidence=pred["prediction_confidence"],
                    required_skills=pred["required_skills"],
                    existing_skills=pred["existing_skills"],
                    missing_skills=pred["missing_skills"],
                    explanation=pred["explanation"],
                )
            )
        db.session.commit()

    return jsonify(
        {
            "predictions": result["top_predictions"],
            "model_info": result["model_info"],
        }
    )


@careers_bp.route("/api/careers", methods=["GET"])
@token_required
def list_careers():
    user = g.current_user
    search = (request.args.get("search") or "").strip().lower()
    demand = (request.args.get("demand") or "").strip().lower()

    roles = CareerRole.query.order_by(CareerRole.id).all()
    latest = (
        CareerAssessment.query.filter_by(user_id=user.id, status="completed")
        .order_by(CareerAssessment.created_at.desc())
        .first()
    )

    compat_map = {}
    if latest:
        pred_result = predict_careers(
            skills_list=[s.to_dict() for s in latest.student_skills],
            soft_skills_list=[ss.to_dict() for ss in latest.soft_skills],
            cgpa=latest.cgpa,
            current_year=latest.current_year,
            projects=[p.to_dict() for p in latest.projects],
            internships=[i.to_dict() for i in latest.internships],
            certifications=[c.to_dict() for c in latest.certifications],
            career_interests=latest.career_interests or [],
            top_n=12,
        )
        compat_map = {item["role_title"]: item for item in pred_result["all_roles"]}

    items = []
    for role in roles:
        d = role.to_dict()
        compat = compat_map.get(role.title)
        d["compatibility_score"] = compat["match_percentage"] if compat else None
        d["prediction_confidence"] = compat["prediction_confidence"] if compat else None
        d["existing_skills"] = compat["existing_skills"] if compat else []
        d["missing_skills"] = compat["missing_skills"] if compat else []
        d["explanation"] = compat["explanation"] if compat else None

        if search:
            haystack = (
                f"{d['title']} {d['overview']} {' '.join(d['common_tools'])} "
                f"{' '.join(s['name'] for s in d['required_technical_skills'])}"
            ).lower()
            if search not in haystack:
                continue
        if demand and demand != "all" and d["demand_level"].lower() != demand:
            continue
        items.append(d)

    # Sort by compatibility if student has an assessment
    if latest:
        items.sort(key=lambda r: r["compatibility_score"] or 0, reverse=True)

    return jsonify(
        {
            "careers": items,
            "model_metadata": get_model_metadata(),
            "has_assessment": bool(latest),
        }
    )
