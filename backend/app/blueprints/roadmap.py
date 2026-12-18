from datetime import datetime, timezone
from flask import Blueprint, g, jsonify, request
from app.extensions import db
from app.ml.catalog import ROLE_BY_TITLE
from app.models import CareerAssessment, LearningRoadmap, RoadmapTask
from app.utils.auth_utils import token_required
from app.utils.scoring import analyze_skill_gaps, generate_learning_roadmap_tasks
from app.utils.validators import sanitize_str, validate_int

roadmap_bp = Blueprint("roadmap", __name__, url_prefix="/api/roadmap")


@roadmap_bp.route("", methods=["GET"])
@token_required
def get_roadmaps():
    user = g.current_user
    role_filter = (request.args.get("role") or "").strip()

    query = LearningRoadmap.query.filter_by(user_id=user.id)
    if role_filter:
        query = query.filter_by(role_title=role_filter)

    roadmaps = query.order_by(LearningRoadmap.updated_at.desc()).all()
    latest_assessment = (
        CareerAssessment.query.filter_by(user_id=user.id, status="completed")
        .order_by(CareerAssessment.created_at.desc())
        .first()
    )
    predicted_roles = [p.role_title for p in latest_assessment.predictions] if latest_assessment else []

    return jsonify(
        {
            "roadmaps": [r.to_dict() for r in roadmaps],
            "predicted_roles": predicted_roles,
        }
    )


@roadmap_bp.route("/generate", methods=["POST"])
@token_required
def generate_roadmap():
    user = g.current_user
    data = request.get_json(silent=True) or {}
    role_title = sanitize_str(data.get("role_title"), 120)
    regenerate = bool(data.get("regenerate", False))
    learning_goal = sanitize_str(data.get("learning_goal"), 255)

    assessment = (
        CareerAssessment.query.filter_by(user_id=user.id, status="completed")
        .order_by(CareerAssessment.created_at.desc())
        .first()
    )
    if not assessment:
        return jsonify({"error": "Complete a career assessment first to generate a personalized roadmap"}), 400

    if not role_title:
        role_title = assessment.predictions[0].role_title if assessment.predictions else "Data Analyst"

    if role_title not in ROLE_BY_TITLE:
        return jsonify({"error": f"Unknown career role: {role_title}"}), 400

    try:
        weekly_hours = validate_int(data.get("weekly_hours_target", 10), 2, 60, "Weekly hours target")
    except ValueError as exc:
        return jsonify({"error": str(exc)}), 400

    existing = LearningRoadmap.query.filter_by(
        user_id=user.id, assessment_id=assessment.id, role_title=role_title
    ).first()

    if existing and not regenerate:
        return jsonify({"message": "Loaded existing roadmap", "roadmap": existing.to_dict()})

    if existing and regenerate:
        db.session.delete(existing)
        db.session.flush()

    skill_map = {s.skill.name: s.proficiency for s in assessment.student_skills if s.skill}
    gap_analysis = analyze_skill_gaps(role_title, skill_map)
    tasks_data = generate_learning_roadmap_tasks(
        role_title=role_title,
        skill_gaps=gap_analysis["gaps"],
        projects_count=len(assessment.projects),
    )

    roadmap = LearningRoadmap(
        user_id=user.id,
        assessment_id=assessment.id,
        role_title=role_title,
        learning_goal=learning_goal or f"Become job-ready for {role_title} interviews and projects",
        weekly_hours_target=weekly_hours,
        completion_percentage=0.0,
    )
    db.session.add(roadmap)
    db.session.flush()

    for t in tasks_data:
        db.session.add(RoadmapTask(roadmap_id=roadmap.id, **t))

    db.session.commit()
    return jsonify({"message": "Personalized roadmap generated", "roadmap": roadmap.to_dict()}), 201


@roadmap_bp.route("/progress", methods=["PUT"])
@token_required
def update_roadmap_progress():
    user = g.current_user
    data = request.get_json(silent=True) or {}
    task_id = data.get("task_id")
    roadmap_id = data.get("roadmap_id")

    if task_id is not None:
        task = (
            RoadmapTask.query.join(LearningRoadmap)
            .filter(RoadmapTask.id == task_id, LearningRoadmap.user_id == user.id)
            .first()
        )
        if not task:
            return jsonify({"error": "Roadmap task not found"}), 404

        is_completed = bool(data.get("is_completed", not task.is_completed))
        task.is_completed = is_completed
        task.completed_at = datetime.now(timezone.utc) if is_completed else None
        task.roadmap.recalculate_progress()
        db.session.commit()
        return jsonify({"message": "Task progress updated", "roadmap": task.roadmap.to_dict()})

    if roadmap_id is not None:
        roadmap = LearningRoadmap.query.filter_by(id=roadmap_id, user_id=user.id).first()
        if not roadmap:
            return jsonify({"error": "Roadmap not found"}), 404

        if "learning_goal" in data:
            goal = sanitize_str(data.get("learning_goal"), 255)
            if goal:
                roadmap.learning_goal = goal
        if "weekly_hours_target" in data and data["weekly_hours_target"] is not None:
            try:
                roadmap.weekly_hours_target = validate_int(
                    data["weekly_hours_target"], 2, 60, "Weekly hours target"
                )
            except ValueError as exc:
                return jsonify({"error": str(exc)}), 400

        db.session.commit()
        return jsonify({"message": "Learning goals updated", "roadmap": roadmap.to_dict()})

    return jsonify({"error": "Provide task_id or roadmap_id to update"}), 400
