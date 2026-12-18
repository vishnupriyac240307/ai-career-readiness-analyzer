from datetime import datetime, timezone
from flask import Blueprint, g, jsonify, request
from sqlalchemy.exc import IntegrityError

from app.extensions import db
from app.models import StudentProfile, User
from app.utils.auth_utils import (
    generate_token,
    hash_password,
    revoke_token,
    token_required,
    verify_password,
)
from app.utils.validators import sanitize_str, validate_email, validate_int

auth_bp = Blueprint("auth", __name__, url_prefix="/api/auth")


@auth_bp.route("/register", methods=["POST"])
def register():
    data = request.get_json(silent=True) or {}

    full_name = sanitize_str(data.get("full_name"), 120)
    email = sanitize_str(data.get("email"), 180).lower()
    password = data.get("password") or ""
    college_name = sanitize_str(data.get("college_name"), 180)
    degree = sanitize_str(data.get("degree"), 80)
    department = sanitize_str(data.get("department"), 120)

    if not full_name or len(full_name) < 2:
        return jsonify({"error": "Full name must be at least 2 characters"}), 400
    if not validate_email(email):
        return jsonify({"error": "A valid email address is required"}), 400
    if not isinstance(password, str) or len(password) < 6:
        return jsonify({"error": "Password must be at least 6 characters"}), 400
    if not college_name or not degree or not department:
        return jsonify({"error": "College name, degree, and department are required"}), 400

    try:
        current_year = validate_int(data.get("current_year", 3), 1, 6, "Current year")
        graduation_year = validate_int(data.get("graduation_year", 2027), 2020, 2035, "Graduation year")
    except ValueError as exc:
        return jsonify({"error": str(exc)}), 400

    if User.query.filter_by(email=email).first():
        return jsonify({"error": "An account with this email already exists"}), 409

    try:
        user = User(
            full_name=full_name,
            email=email,
            password_hash=hash_password(password),
            role="student",
            last_login_at=datetime.now(timezone.utc),
        )
        db.session.add(user)
        db.session.flush()

        profile = StudentProfile(
            user_id=user.id,
            college_name=college_name,
            degree=degree,
            department=department,
            current_year=current_year,
            graduation_year=graduation_year,
            cgpa=data.get("cgpa"),
            academic_performance=sanitize_str(data.get("academic_performance"), 60) or "First Class",
            career_interests=[],
        )
        db.session.add(profile)
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        return jsonify({"error": "An account with this email already exists"}), 409
    except Exception:
        db.session.rollback()
        return jsonify({"error": "Failed to register user"}), 500

    token = generate_token(user)
    return (
        jsonify(
            {
                "message": "Registration successful",
                "token": token,
                "user": user.to_dict(),
                "profile": profile.to_dict(),
            }
        ),
        201,
    )


@auth_bp.route("/login", methods=["POST"])
def login():
    data = request.get_json(silent=True) or {}
    email = sanitize_str(data.get("email"), 180).lower()
    password = data.get("password") or ""

    if not validate_email(email) or not password:
        return jsonify({"error": "Email and password are required"}), 400

    user = User.query.filter_by(email=email).first()
    if not user or not verify_password(user.password_hash, password):
        return jsonify({"error": "Invalid email or password"}), 401

    if not user.is_active:
        return jsonify({"error": "Account is deactivated"}), 403

    user.last_login_at = datetime.now(timezone.utc)
    db.session.commit()

    token = generate_token(user)
    return jsonify(
        {
            "message": "Login successful",
            "token": token,
            "user": user.to_dict(),
            "profile": user.profile.to_dict() if user.profile else None,
        }
    )


@auth_bp.route("/logout", methods=["POST"])
@token_required
def logout():
    revoke_token(g.auth_token)
    return jsonify({"message": "Logged out successfully"})


@auth_bp.route("/forgot-password", methods=["POST"])
def forgot_password():
    data = request.get_json(silent=True) or {}
    email = sanitize_str(data.get("email"), 180).lower()
    if not validate_email(email):
        return jsonify({"error": "Please enter a valid email address"}), 400

    # Non-enumerating safe response
    return jsonify(
        {
            "message": "If an account exists for that email, password reset instructions have been queued.",
            "email": email,
        }
    )


@auth_bp.route("/me", methods=["GET"])
@token_required
def get_me():
    user = g.current_user
    return jsonify(
        {
            "user": user.to_dict(),
            "profile": user.profile.to_dict() if user.profile else None,
        }
    )
