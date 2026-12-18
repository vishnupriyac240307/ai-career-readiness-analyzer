from flask import Blueprint, g, jsonify, request
from app.extensions import db
from app.models import StudentProfile
from app.utils.auth_utils import token_required
from app.utils.validators import sanitize_str, validate_float, validate_int

student_bp = Blueprint("student", __name__, url_prefix="/api/student")


@student_bp.route("/profile", methods=["GET"])
@token_required
def get_profile():
    user = g.current_user
    if not user.profile:
        profile = StudentProfile(user_id=user.id)
        db.session.add(profile)
        db.session.commit()
    else:
        profile = user.profile
    return jsonify({"user": user.to_dict(), "profile": profile.to_dict()})


@student_bp.route("/profile", methods=["PUT"])
@token_required
def update_profile():
    user = g.current_user
    data = request.get_json(silent=True) or {}

    profile = user.profile
    if not profile:
        profile = StudentProfile(user_id=user.id)
        db.session.add(profile)

    if "full_name" in data:
        full_name = sanitize_str(data.get("full_name"), 120)
        if len(full_name) < 2:
            return jsonify({"error": "Full name must be at least 2 characters"}), 400
        user.full_name = full_name

    for field, max_len in [
        ("college_name", 180),
        ("degree", 80),
        ("department", 120),
        ("academic_performance", 60),
        ("bio", 1000),
        ("linkedin_url", 255),
        ("github_url", 255),
    ]:
        if field in data:
            setattr(profile, field, sanitize_str(data.get(field), max_len))

    try:
        if "current_year" in data and data["current_year"] is not None:
            profile.current_year = validate_int(data["current_year"], 1, 6, "Current year")
        if "graduation_year" in data and data["graduation_year"] is not None:
            profile.graduation_year = validate_int(data["graduation_year"], 2020, 2035, "Graduation year")
        if "cgpa" in data and data["cgpa"] is not None and data["cgpa"] != "":
            profile.cgpa = validate_float(data["cgpa"], 0.0, 10.0, "CGPA")
    except ValueError as exc:
        return jsonify({"error": str(exc)}), 400

    if "career_interests" in data and isinstance(data["career_interests"], list):
        profile.career_interests = [sanitize_str(item, 80) for item in data["career_interests"] if sanitize_str(item, 80)]

    db.session.commit()
    return jsonify({"message": "Profile updated", "user": user.to_dict(), "profile": profile.to_dict()})
