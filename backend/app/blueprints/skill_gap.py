from flask import Blueprint, g, jsonify, request
from app.extensions import db
from app.ml.catalog import ROLE_BY_TITLE
from app.models import CareerAssessment, SkillGap
from app.utils.auth_utils import token_required
from app.utils.scoring import analyze_skill_gaps

skill_gap_bp = Blueprint("skill_gap", __name__, url_prefix="/api/skill-gap")


def _get_student_skill_map(assessment: CareerAssessment) -> dict[str, int]:
    return {s.skill.name: s.proficiency for s in assessment.student_skills if s.skill}


@skill_gap_bp.route("", methods=["GET"])
@token_required
def get_skill_gaps():
    user = g.current_user
    role_filter = (request.args.get("role") or "").strip()
    assessment_id = request.args.get("assessment_id", type=int)

    if assessment_id:
        assessment = CareerAssessment.query.filter_by(id=assessment_id, user_id=user.id).first()
    else:
        assessment = (
            CareerAssessment.query.filter_by(user_id=user.id, status="completed")
            .order_by(CareerAssessment.created_at.desc())
            .first()
        )

    if not assessment:
        return jsonify({"roles": [], "selected_role": None, "gaps": []})

    skill_map = _get_student_skill_map(assessment)
    predicted_roles = [p.role_title for p in assessment.predictions]
    if not predicted_roles:
        predicted_roles = ["Data Analyst", "Full Stack Developer"]

    target_role = role_filter if role_filter in ROLE_BY_TITLE else predicted_roles[0]
    analysis = analyze_skill_gaps(target_role, skill_map)

    return jsonify(
        {
            "assessment_id": assessment.id,
            "predicted_roles": predicted_roles,
            "selected_role": target_role,
            **analysis,
        }
    )


@skill_gap_bp.route("", methods=["POST"])
@token_required
def compute_skill_gap():
    user = g.current_user
    data = request.get_json(silent=True) or {}
    role_title = (data.get("role_title") or "").strip()
    if role_title not in ROLE_BY_TITLE:
        return jsonify({"error": "A valid target career role_title is required"}), 400

    assessment_id = data.get("assessment_id")
    assessment = None
    if assessment_id:
        assessment = CareerAssessment.query.filter_by(id=assessment_id, user_id=user.id).first()
    else:
        assessment = (
            CareerAssessment.query.filter_by(user_id=user.id, status="completed")
            .order_by(CareerAssessment.created_at.desc())
            .first()
        )

    if isinstance(data.get("skills"), list):
        skill_map = {s["name"]: int(s.get("proficiency", 0)) for s in data["skills"] if s.get("name")}
    elif assessment:
        skill_map = _get_student_skill_map(assessment)
    else:
        skill_map = {}

    analysis = analyze_skill_gaps(role_title, skill_map)

    if assessment:
        SkillGap.query.filter_by(assessment_id=assessment.id, role_title=role_title).delete()
        for gap in analysis["gaps"]:
            db.session.add(
                SkillGap(
                    assessment_id=assessment.id,
                    user_id=user.id,
                    role_title=role_title,
                    skill_name=gap["skill_name"],
                    status=gap["status"],
                    current_proficiency=gap["current_proficiency"],
                    target_proficiency=gap["target_proficiency"],
                    priority=gap["priority"],
                    estimated_duration=gap["estimated_duration"],
                    recommended_resources=gap["recommended_resources"],
                )
            )
        db.session.commit()

    return jsonify(
        {
            "assessment_id": assessment.id if assessment else None,
            **analysis,
        }
    )
