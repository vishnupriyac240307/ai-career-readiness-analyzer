from collections import Counter, defaultdict
from flask import Blueprint, jsonify
from app.models import (
    CareerAssessment,
    CareerPrediction,
    LearningRoadmap,
    SkillGap,
    User,
)
from app.utils.auth_utils import admin_required

admin_bp = Blueprint("admin", __name__, url_prefix="/api/admin")


@admin_bp.route("/analytics", methods=["GET"])
@admin_required
def get_admin_analytics():
    students = User.query.filter_by(role="student").order_by(User.created_at.desc()).all()
    completed_assessments = CareerAssessment.query.filter_by(status="completed").all()

    total_students = len(students)
    total_assessments = len(completed_assessments)
    avg_readiness = (
        round(sum(a.overall_readiness_score for a in completed_assessments) / total_assessments, 1)
        if total_assessments
        else 0.0
    )

    # Most recommended career roles (Rank #1 across completed assessments)
    top_role_counts = Counter()
    role_match_sums = defaultdict(list)
    for pred in CareerPrediction.query.filter_by(rank=1).all():
        top_role_counts[pred.role_title] += 1
        role_match_sums[pred.role_title].append(pred.match_percentage)

    most_recommended_roles = [
        {
            "role_title": role,
            "count": count,
            "avg_match_percentage": round(sum(role_match_sums[role]) / len(role_match_sums[role]), 1),
        }
        for role, count in top_role_counts.most_common(8)
    ]

    # Most common skill gaps across top-role assessments
    gap_counter = Counter()
    gap_priority = {}
    for gap in SkillGap.query.filter(SkillGap.status.in_(["missing", "needs_improvement"])).all():
        gap_counter[gap.skill_name] += 1
        if gap.skill_name not in gap_priority or gap.priority == "High Priority":
            gap_priority[gap.skill_name] = gap.priority

    most_common_skill_gaps = [
        {
            "skill_name": skill,
            "occurrences": count,
            "priority": gap_priority.get(skill, "Medium Priority"),
        }
        for skill, count in gap_counter.most_common(10)
    ]

    # Readiness level distribution
    level_order = ["Beginner", "Developing", "Intermediate", "Career Ready", "Highly Prepared"]
    level_counts = Counter(a.readiness_level for a in completed_assessments)
    readiness_distribution = [{"level": lvl, "count": level_counts.get(lvl, 0)} for lvl in level_order]

    # Student activity overview
    student_activity = []
    for student in students:
        s_assessments = (
            CareerAssessment.query.filter_by(user_id=student.id, status="completed")
            .order_by(CareerAssessment.created_at.desc())
            .all()
        )
        latest = s_assessments[0] if s_assessments else None
        top_role = latest.predictions[0].role_title if (latest and latest.predictions) else "Not Assessed"
        latest_roadmap = (
            LearningRoadmap.query.filter_by(user_id=student.id)
            .order_by(LearningRoadmap.updated_at.desc())
            .first()
        )
        student_activity.append(
            {
                "id": student.id,
                "full_name": student.full_name,
                "email": student.email,
                "college_name": student.profile.college_name if student.profile else "",
                "department": student.profile.department if student.profile else "",
                "current_year": student.profile.current_year if student.profile else None,
                "assessments_count": len(s_assessments),
                "latest_readiness_score": round(latest.overall_readiness_score, 1) if latest else None,
                "readiness_level": latest.readiness_level if latest else "Pending",
                "top_recommended_role": top_role,
                "roadmap_progress": round(latest_roadmap.completion_percentage, 1) if latest_roadmap else 0.0,
                "last_active": (
                    student.last_login_at.isoformat()
                    if student.last_login_at
                    else (student.created_at.isoformat() if student.created_at else None)
                ),
            }
        )

    return jsonify(
        {
            "summary": {
                "total_students": total_students,
                "total_assessments_completed": total_assessments,
                "average_readiness_score": avg_readiness,
                "active_roadmaps": LearningRoadmap.query.count(),
            },
            "most_recommended_roles": most_recommended_roles,
            "most_common_skill_gaps": most_common_skill_gaps,
            "readiness_distribution": readiness_distribution,
            "student_activity": student_activity,
        }
    )
