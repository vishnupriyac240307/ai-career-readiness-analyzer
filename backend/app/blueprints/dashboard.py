from collections import defaultdict
from flask import Blueprint, g, jsonify
from app.models import AssessmentHistory, CareerAssessment, LearningRoadmap
from app.utils.auth_utils import token_required
from app.utils.scoring import analyze_skill_gaps

dashboard_bp = Blueprint("dashboard", __name__, url_prefix="/api/dashboard")

RADAR_CATEGORIES = [
    "Programming",
    "Web Development",
    "Database",
    "Data Analytics",
    "AI/ML",
    "Cloud & DevOps",
]


@dashboard_bp.route("/overview", methods=["GET"])
@token_required
def get_dashboard_overview():
    user = g.current_user
    profile = user.profile

    latest = (
        CareerAssessment.query.filter_by(user_id=user.id, status="completed")
        .order_by(CareerAssessment.created_at.desc())
        .first()
    )
    has_draft = (
        CareerAssessment.query.filter_by(user_id=user.id, status="draft").first() is not None
    )

    if not latest:
        return jsonify(
            {
                "has_assessment": False,
                "has_draft": has_draft,
                "student": {
                    "full_name": user.full_name,
                    "email": user.email,
                    "college_name": profile.college_name if profile else "",
                    "degree": profile.degree if profile else "",
                    "department": profile.department if profile else "",
                    "current_year": profile.current_year if profile else 3,
                },
                "overview": {
                    "readiness_score": 0,
                    "readiness_level": "Not Assessed",
                    "top_recommended_career": None,
                    "overall_skill_completion": 0,
                    "roadmap_progress": 0,
                    "latest_analysis_date": None,
                },
            }
        )

    predictions = [p.to_dict() for p in latest.predictions]
    top_pred = predictions[0] if predictions else None

    # Technical skills radar (6 canonical categories, scaled 0-100)
    cat_profs = defaultdict(list)
    skills_serialized = []
    for ss in latest.student_skills:
        if ss.skill:
            skills_serialized.append(ss.to_dict())
            cat_profs[ss.skill.category].append(ss.proficiency)

    radar_data = []
    for cat in RADAR_CATEGORIES:
        profs = cat_profs.get(cat, [])
        avg_100 = round((sum(profs) / len(profs)) * 20.0, 1) if profs else 0.0
        radar_data.append({"category": cat, "score": avg_100, "skill_count": len(profs)})

    # Strongest technical skills
    strongest_skills = sorted(skills_serialized, key=lambda s: s["proficiency"], reverse=True)[:5]

    # Skill gap summary for top role
    skill_map = {s["name"]: s["proficiency"] for s in skills_serialized}
    top_role_title = top_pred["role_title"] if top_pred else "Data Analyst"
    gap_analysis = analyze_skill_gaps(top_role_title, skill_map)
    gaps = gap_analysis["gaps"]
    critical_missing_skills = [g_item for g_item in gaps if g_item["status"] in ("missing", "needs_improvement")][:5]

    # Overall skill completion % against top role
    if gaps:
        ratios = [min(1.0, g_item["current_proficiency"] / max(1, g_item["target_proficiency"])) for g_item in gaps]
        overall_skill_completion = round((sum(ratios) / len(ratios)) * 100.0, 1)
    else:
        overall_skill_completion = 0.0

    # Roadmap progress & phase breakdown
    roadmap = (
        LearningRoadmap.query.filter_by(user_id=user.id, assessment_id=latest.id, role_title=top_role_title)
        .order_by(LearningRoadmap.updated_at.desc())
        .first()
    )
    if not roadmap:
        roadmap = (
            LearningRoadmap.query.filter_by(user_id=user.id)
            .order_by(LearningRoadmap.updated_at.desc())
            .first()
        )

    roadmap_progress = round(roadmap.completion_percentage, 1) if roadmap else 0.0
    learning_phase_progress = []
    if roadmap:
        phase_map = defaultdict(lambda: {"total": 0, "completed": 0, "phase_number": 1})
        for t in roadmap.tasks:
            phase_map[t.phase]["total"] += 1
            phase_map[t.phase]["phase_number"] = t.phase_number
            if t.is_completed:
                phase_map[t.phase]["completed"] += 1
        for phase_name, stats in sorted(phase_map.items(), key=lambda x: x[1]["phase_number"]):
            pct = round((stats["completed"] / stats["total"]) * 100.0, 1) if stats["total"] else 0.0
            learning_phase_progress.append(
                {
                    "phase": phase_name.split("–")[-1].strip() if "–" in phase_name else phase_name,
                    "full_phase": phase_name,
                    "completed": stats["completed"],
                    "total": stats["total"],
                    "percentage": pct,
                }
            )

    # Recommended next actions (dynamic)
    next_actions = []
    for item in critical_missing_skills[:2]:
        next_actions.append(
            {
                "title": f"Close {item['skill_name']} gap ({item['priority']})",
                "detail": f"Advance from {item['current_proficiency']}/5 to {item['target_proficiency']}/5 ({item['estimated_duration']})",
                "type": "skill",
            }
        )
    if roadmap:
        next_task = next((t for t in roadmap.tasks if not t.is_completed), None)
        if next_task:
            next_actions.append(
                {
                    "title": f"Complete roadmap task: {next_task.topic}",
                    "detail": f"{next_task.phase} • Est. {next_task.estimated_duration}",
                    "type": "roadmap",
                }
            )
    if latest.category_scores.get("internships", 0) < 50:
        next_actions.append(
            {
                "title": "Build domain internship or open-source experience",
                "detail": "Target a 2-3 month internship or significant capstone repository on GitHub.",
                "type": "experience",
            }
        )

    history = (
        AssessmentHistory.query.filter_by(user_id=user.id)
        .order_by(AssessmentHistory.created_at.desc())
        .limit(6)
        .all()
    )

    return jsonify(
        {
            "has_assessment": True,
            "has_draft": has_draft,
            "student": {
                "full_name": user.full_name,
                "email": user.email,
                "college_name": profile.college_name if profile else "",
                "degree": latest.degree,
                "department": latest.department,
                "current_year": latest.current_year,
            },
            "overview": {
                "readiness_score": round(latest.overall_readiness_score, 1),
                "readiness_level": latest.readiness_level,
                "top_recommended_career": top_pred,
                "overall_skill_completion": overall_skill_completion,
                "roadmap_progress": roadmap_progress,
                "latest_analysis_date": latest.created_at.isoformat() if latest.created_at else None,
            },
            "category_scores": latest.category_scores,
            "strengths": latest.strengths,
            "areas_for_improvement": latest.areas_for_improvement,
            "radar_data": radar_data,
            "top_predictions": predictions,
            "strongest_skills": strongest_skills,
            "skill_gap_breakdown": gaps,
            "critical_missing_skills": critical_missing_skills,
            "learning_phase_progress": learning_phase_progress,
            "active_roadmap": roadmap.to_dict() if roadmap else None,
            "recommended_next_actions": next_actions[:4],
            "recent_history": [h.to_dict() for h in history],
        }
    )
