from flask import Blueprint, g, jsonify, request
from app.extensions import db
from app.ml.catalog import DEFAULT_ASSESSMENT_SKILLS, ROLE_TITLES, SOFT_SKILLS_LIST
from app.ml.predictor import predict_careers
from app.models import (
    AssessmentHistory,
    CareerAssessment,
    CareerPrediction,
    CareerRole,
    Certification,
    Internship,
    LearningRoadmap,
    Project,
    RoadmapTask,
    Skill,
    SkillGap,
    SoftSkill,
    StudentProfile,
    StudentSkill,
)
from app.utils.auth_utils import token_required
from app.utils.scoring import (
    analyze_skill_gaps,
    calculate_readiness_score,
    generate_learning_roadmap_tasks,
)
from app.utils.validators import sanitize_str, validate_float, validate_int

assessment_bp = Blueprint("assessment", __name__, url_prefix="/api/assessment")


def _get_or_create_skill(name: str, category: str = "Custom", is_custom: bool = True) -> Skill:
    existing = Skill.query.filter(db.func.lower(Skill.name) == name.lower()).first()
    if existing:
        return existing
    skill = Skill(name=name, category=category or "Custom", is_custom=is_custom)
    db.session.add(skill)
    db.session.flush()
    return skill


def _populate_assessment_children(assessment: CareerAssessment, user_id: int, data: dict):
    # Clear existing child records when updating a draft or rewriting
    StudentSkill.query.filter_by(assessment_id=assessment.id).delete()
    Project.query.filter_by(assessment_id=assessment.id).delete()
    Internship.query.filter_by(assessment_id=assessment.id).delete()
    Certification.query.filter_by(assessment_id=assessment.id).delete()
    SoftSkill.query.filter_by(assessment_id=assessment.id).delete()
    db.session.flush()

    seen_skill_ids = set()
    skills_payload = data.get("skills") or []
    normalized_skills = []
    for item in skills_payload:
        s_name = sanitize_str(item.get("name"), 100)
        if not s_name:
            continue
        prof = validate_int(item.get("proficiency", 3), 1, 5, f"Proficiency for {s_name}")
        cat = sanitize_str(item.get("category"), 80) or "Custom"
        skill_obj = _get_or_create_skill(s_name, cat, is_custom=bool(item.get("is_custom", True)))
        if skill_obj.id in seen_skill_ids:
            continue
        seen_skill_ids.add(skill_obj.id)
        db.session.add(
            StudentSkill(
                assessment_id=assessment.id,
                user_id=user_id,
                skill_id=skill_obj.id,
                proficiency=prof,
            )
        )
        normalized_skills.append({"name": skill_obj.name, "category": skill_obj.category, "proficiency": prof})

    normalized_projects = []
    for p in data.get("projects") or []:
        title = sanitize_str(p.get("title"), 160)
        if not title:
            continue
        techs = [sanitize_str(t, 60) for t in (p.get("technologies") or []) if sanitize_str(t, 60)]
        proj = Project(
            assessment_id=assessment.id,
            user_id=user_id,
            title=title,
            description=sanitize_str(p.get("description"), 2000),
            technologies=techs,
            complexity=sanitize_str(p.get("complexity"), 40) or "Intermediate",
            completion_status=sanitize_str(p.get("completion_status"), 40) or "Completed",
            github_url=sanitize_str(p.get("github_url"), 255) or None,
            live_demo_url=sanitize_str(p.get("live_demo_url"), 255) or None,
        )
        db.session.add(proj)
        normalized_projects.append(
            {
                "title": proj.title,
                "description": proj.description,
                "technologies": techs,
                "complexity": proj.complexity,
                "completion_status": proj.completion_status,
                "github_url": proj.github_url,
                "live_demo_url": proj.live_demo_url,
            }
        )

    normalized_internships = []
    for intern in data.get("internships") or []:
        company = sanitize_str(intern.get("company_name"), 160)
        has_exp = bool(intern.get("has_experience", bool(company)))
        if not has_exp or not company:
            continue
        dur = validate_float(intern.get("duration_months", 2.0), 0.5, 48.0, "Internship duration")
        domain = sanitize_str(intern.get("domain"), 120) or "Software Engineering"
        role_title = sanitize_str(intern.get("role_title"), 120) or None
        db.session.add(
            Internship(
                assessment_id=assessment.id,
                user_id=user_id,
                has_experience=True,
                company_name=company,
                duration_months=dur,
                domain=domain,
                role_title=role_title,
            )
        )
        normalized_internships.append(
            {
                "has_experience": True,
                "company_name": company,
                "duration_months": dur,
                "domain": domain,
                "role_title": role_title,
            }
        )

    normalized_certs = []
    for cert in data.get("certifications") or []:
        title = sanitize_str(cert.get("title"), 180)
        org = sanitize_str(cert.get("issuing_organisation"), 160)
        if not title:
            continue
        year_val = cert.get("year_obtained")
        parsed_year = validate_int(year_val, 2015, 2035, "Certification year") if year_val else None
        db.session.add(
            Certification(
                assessment_id=assessment.id,
                user_id=user_id,
                title=title,
                issuing_organisation=org or "Verified Provider",
                year_obtained=parsed_year,
                credential_url=sanitize_str(cert.get("credential_url"), 255) or None,
            )
        )
        normalized_certs.append({"title": title, "issuing_organisation": org})

    seen_soft = set()
    normalized_soft = []
    for ss in data.get("soft_skills") or []:
        ss_name = sanitize_str(ss.get("name"), 80)
        if not ss_name or ss_name.lower() in seen_soft:
            continue
        seen_soft.add(ss_name.lower())
        rating = validate_int(ss.get("rating", 3), 1, 5, f"Soft skill {ss_name}")
        db.session.add(
            SoftSkill(
                assessment_id=assessment.id,
                user_id=user_id,
                name=ss_name,
                rating=rating,
            )
        )
        normalized_soft.append({"name": ss_name, "rating": rating})

    return (
        normalized_skills,
        normalized_projects,
        normalized_internships,
        normalized_certs,
        normalized_soft,
    )


@assessment_bp.route("", methods=["GET"])
@token_required
def get_assessment():
    user = g.current_user
    latest_completed = (
        CareerAssessment.query.filter_by(user_id=user.id, status="completed")
        .order_by(CareerAssessment.created_at.desc())
        .first()
    )
    latest_draft = (
        CareerAssessment.query.filter_by(user_id=user.id, status="draft")
        .order_by(CareerAssessment.updated_at.desc())
        .first()
    )

    skills_catalog = [s.to_dict() for s in Skill.query.order_by(Skill.category, Skill.name).all()]
    if not skills_catalog:
        skills_catalog = [{"name": n, "category": c, "is_custom": False} for n, c in DEFAULT_ASSESSMENT_SKILLS]

    return jsonify(
        {
            "latest_assessment": latest_completed.to_dict(include_details=True) if latest_completed else None,
            "draft_assessment": latest_draft.to_dict(include_details=True) if latest_draft else None,
            "catalog": {
                "skills": skills_catalog,
                "soft_skills": SOFT_SKILLS_LIST,
                "career_roles": ROLE_TITLES,
            },
        }
    )


@assessment_bp.route("", methods=["POST"])
@token_required
def submit_assessment():
    user = g.current_user
    data = request.get_json(silent=True) or {}
    is_draft = bool(data.get("is_draft", False))

    try:
        current_step = validate_int(data.get("current_step", 1 if is_draft else 6), 1, 6, "Current step")
        current_year = validate_int(data.get("current_year", 3), 1, 6, "Current year")
        graduation_year = validate_int(data.get("graduation_year", 2027), 2020, 2035, "Graduation year")
        cgpa = validate_float(data.get("cgpa", 7.5), 0.0, 10.0, "CGPA")
    except ValueError as exc:
        return jsonify({"error": str(exc)}), 400

    degree = sanitize_str(data.get("degree"), 80) or (user.profile.degree if user.profile else "B.Tech")
    department = sanitize_str(data.get("department"), 120) or (user.profile.department if user.profile else "Computer Science")
    academic_performance = sanitize_str(data.get("academic_performance"), 60) or "First Class"
    career_interests = [
        sanitize_str(i, 80) for i in (data.get("career_interests") or []) if sanitize_str(i, 80)
    ]

    try:
        if is_draft:
            assessment = (
                CareerAssessment.query.filter_by(user_id=user.id, status="draft")
                .order_by(CareerAssessment.updated_at.desc())
                .first()
            )
            if not assessment:
                assessment = CareerAssessment(user_id=user.id, status="draft")
                db.session.add(assessment)
        else:
            # If completing from a draft, convert the draft or create a clean completed record
            assessment = CareerAssessment(user_id=user.id, status="completed")
            db.session.add(assessment)

        assessment.current_step = current_step
        assessment.degree = degree
        assessment.department = department
        assessment.current_year = current_year
        assessment.graduation_year = graduation_year
        assessment.cgpa = cgpa
        assessment.academic_performance = academic_performance
        assessment.career_interests = career_interests
        db.session.flush()

        (
            norm_skills,
            norm_projects,
            norm_internships,
            norm_certs,
            norm_soft,
        ) = _populate_assessment_children(assessment, user.id, data)

        # Sync profile academic & career interest snapshot
        profile = user.profile or StudentProfile(user_id=user.id)
        if not user.profile:
            db.session.add(profile)
        profile.degree = degree
        profile.department = department
        profile.current_year = current_year
        profile.graduation_year = graduation_year
        profile.cgpa = cgpa
        profile.academic_performance = academic_performance
        profile.career_interests = career_interests

        if is_draft:
            db.session.commit()
            return jsonify({"message": "Assessment progress saved", "assessment": assessment.to_dict(include_details=True)})

        # Clear older drafts once submitted
        CareerAssessment.query.filter_by(user_id=user.id, status="draft").delete()

        # 1. Calculate dynamic Career Readiness Score
        readiness = calculate_readiness_score(
            skills_list=norm_skills,
            cgpa=cgpa,
            academic_performance=academic_performance,
            projects=norm_projects,
            internships=norm_internships,
            certifications=norm_certs,
            soft_skills=norm_soft,
        )
        assessment.overall_readiness_score = readiness["overall_score"]
        assessment.readiness_level = readiness["readiness_level"]
        assessment.category_scores = readiness["category_scores"]
        assessment.strengths = readiness["strengths"]
        assessment.areas_for_improvement = readiness["areas_for_improvement"]

        # 2. Run calibrated ML Career Prediction Engine
        prediction_result = predict_careers(
            skills_list=norm_skills,
            soft_skills_list=norm_soft,
            cgpa=cgpa,
            current_year=current_year,
            projects=norm_projects,
            internships=norm_internships,
            certifications=norm_certs,
            career_interests=career_interests,
            top_n=5,
        )
        top_5 = prediction_result["top_predictions"]

        role_lookup = {r.title: r.id for r in CareerRole.query.all()}
        for pred in top_5:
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

        # 3. Compute & persist Skill Gaps for the Top 5 predicted roles
        skill_map = {s["name"]: s["proficiency"] for s in norm_skills}
        top_role_gaps = []
        for idx, pred in enumerate(top_5):
            gap_result = analyze_skill_gaps(pred["role_title"], skill_map)
            for gap in gap_result["gaps"]:
                db.session.add(
                    SkillGap(
                        assessment_id=assessment.id,
                        user_id=user.id,
                        role_title=pred["role_title"],
                        skill_name=gap["skill_name"],
                        status=gap["status"],
                        current_proficiency=gap["current_proficiency"],
                        target_proficiency=gap["target_proficiency"],
                        priority=gap["priority"],
                        estimated_duration=gap["estimated_duration"],
                        recommended_resources=gap["recommended_resources"],
                    )
                )
            if idx == 0:
                top_role_gaps = gap_result["gaps"]

        # 4. Generate initial personalized 5-phase learning roadmap for #1 role
        top_role_title = top_5[0]["role_title"] if top_5 else "Full Stack Developer"
        roadmap = LearningRoadmap(
            user_id=user.id,
            assessment_id=assessment.id,
            role_title=top_role_title,
            learning_goal=f"Become interview-ready for {top_role_title} roles",
            weekly_hours_target=10,
            completion_percentage=0.0,
        )
        db.session.add(roadmap)
        db.session.flush()

        roadmap_tasks = generate_learning_roadmap_tasks(
            role_title=top_role_title,
            skill_gaps=top_role_gaps,
            projects_count=len(norm_projects),
        )
        for task in roadmap_tasks:
            db.session.add(RoadmapTask(roadmap_id=roadmap.id, **task))

        # 5. Record AssessmentHistory entry
        history = AssessmentHistory(
            user_id=user.id,
            assessment_id=assessment.id,
            readiness_score=readiness["overall_score"],
            readiness_level=readiness["readiness_level"],
            top_predicted_role=top_role_title,
            top_match_percentage=top_5[0]["match_percentage"] if top_5 else 0.0,
            category_scores=readiness["category_scores"],
            top_predictions_snapshot=[
                {
                    "role_title": p["role_title"],
                    "match_percentage": p["match_percentage"],
                    "prediction_confidence": p["prediction_confidence"],
                }
                for p in top_5
            ],
            missing_skills_count=len(top_5[0]["missing_skills"]) if top_5 else 0,
        )
        db.session.add(history)
        db.session.commit()

        return (
            jsonify(
                {
                    "message": "Assessment analyzed successfully",
                    "assessment": assessment.to_dict(include_details=True),
                    "readiness": readiness,
                    "predictions": top_5,
                    "roadmap_id": roadmap.id,
                }
            ),
            201,
        )
    except ValueError as exc:
        db.session.rollback()
        return jsonify({"error": str(exc)}), 400
    except Exception as exc:
        db.session.rollback()
        return jsonify({"error": f"Failed to analyze assessment: {str(exc)}"}), 500


@assessment_bp.route("/history", methods=["GET"])
@token_required
def get_assessment_history():
    user = g.current_user
    entries = (
        AssessmentHistory.query.filter_by(user_id=user.id)
        .order_by(AssessmentHistory.created_at.desc())
        .all()
    )

    roadmaps = (
        LearningRoadmap.query.filter_by(user_id=user.id)
        .order_by(LearningRoadmap.updated_at.desc())
        .all()
    )

    serialized = []
    for idx, entry in enumerate(entries):
        item = entry.to_dict()
        # Compare against the chronologically previous entry (entries[idx + 1] because sorted desc)
        if idx + 1 < len(entries):
            prev = entries[idx + 1]
            item["score_delta"] = round(entry.readiness_score - prev.readiness_score, 1)
        else:
            item["score_delta"] = 0.0
        serialized.append(item)

    return jsonify(
        {
            "history": serialized,
            "roadmaps": [r.to_dict() for r in roadmaps],
        }
    )
