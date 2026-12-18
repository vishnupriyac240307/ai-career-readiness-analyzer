"""Deterministic Career Readiness scoring, Skill-Gap analysis, and 5-Phase Roadmap generator."""

from app.ml.catalog import ROLE_BY_TITLE, SKILL_RESOURCES, SOFT_SKILLS_LIST
from app.utils.validators import normalize_cgpa_to_10

READINESS_WEIGHTS = {
    "technical_skills": 0.35,
    "academic_performance": 0.15,
    "projects": 0.15,
    "internships": 0.10,
    "certifications": 0.10,
    "soft_skills": 0.15,
}


def get_readiness_level(score: float) -> str:
    if score < 40:
        return "Beginner"
    if score < 60:
        return "Developing"
    if score < 75:
        return "Intermediate"
    if score < 90:
        return "Career Ready"
    return "Highly Prepared"


def calculate_readiness_score(
    skills_list: list[dict],
    cgpa: float,
    academic_performance: str,
    projects: list[dict],
    internships: list[dict],
    certifications: list[dict],
    soft_skills: list[dict],
) -> dict:
    """
    Computes dynamic readiness score out of 100 using exact category weights:
    Technical Skills 35%, Academic Performance 15%, Projects 15%,
    Internships 10%, Certifications 10%, Soft Skills 15%.
    """
    # 1. Technical Skills (0-100): Breadth + Depth across proficiencies 1-5
    if skills_list:
        proficiencies = [max(1, min(5, int(s.get("proficiency", 1)))) for s in skills_list]
        avg_prof = sum(proficiencies) / len(proficiencies)
        depth_score = (avg_prof / 5.0) * 60.0
        # Reward having >= 8 meaningful skills (proficient skills weigh more)
        weighted_count = sum(p / 5.0 for p in proficiencies)
        breadth_score = min(1.0, weighted_count / 7.5) * 40.0
        technical_score = round(min(100.0, depth_score + breadth_score), 1)
    else:
        technical_score = 0.0

    # 2. Academic Performance (0-100)
    cgpa_10 = normalize_cgpa_to_10(float(cgpa or 0.0))
    cgpa_component = (cgpa_10 / 10.0) * 85.0
    perf_bonus_map = {
        "Distinction": 15.0,
        "First Class with Distinction": 15.0,
        "First Class": 12.0,
        "Second Class": 8.0,
        "Average": 5.0,
    }
    perf_bonus = perf_bonus_map.get(academic_performance, 10.0)
    academic_score = round(min(100.0, cgpa_component + perf_bonus), 1)

    # 3. Projects (0-100)
    if projects:
        complexity_pts = {"Beginner": 14.0, "Intermediate": 22.0, "Advanced": 30.0}
        status_mult = {"Completed": 1.0, "In Progress": 0.65, "Planned": 0.25}
        total_proj_pts = 0.0
        for p in projects:
            base = complexity_pts.get(p.get("complexity", "Intermediate"), 20.0)
            mult = status_mult.get(p.get("completion_status", "Completed"), 0.8)
            link_bonus = 4.0 if p.get("github_url") else 0.0
            demo_bonus = 4.0 if p.get("live_demo_url") else 0.0
            tech_bonus = min(4.0, len(p.get("technologies") or []))
            total_proj_pts += (base * mult) + link_bonus + demo_bonus + tech_bonus
        projects_score = round(min(100.0, total_proj_pts), 1)
    else:
        projects_score = 0.0

    # 4. Internships (0-100)
    valid_internships = [i for i in internships if i.get("has_experience", True) and i.get("company_name")]
    if valid_internships:
        total_months = sum(float(i.get("duration_months", 1.0) or 1.0) for i in valid_internships)
        count_pts = min(45.0, len(valid_internships) * 28.0)
        duration_pts = min(55.0, (total_months / 6.0) * 55.0)
        internships_score = round(min(100.0, count_pts + duration_pts), 1)
    else:
        internships_score = 0.0

    # 5. Certifications (0-100)
    valid_certs = [c for c in certifications if c.get("title")]
    if valid_certs:
        cert_score_raw = min(100.0, len(valid_certs) * 32.0 + 12.0)
        certifications_score = round(cert_score_raw, 1)
    else:
        certifications_score = 0.0

    # 6. Soft Skills (0-100)
    if soft_skills:
        ratings = [max(1, min(5, int(ss.get("rating", 3)))) for ss in soft_skills]
        avg_soft = sum(ratings) / len(ratings)
        coverage = min(1.0, len(ratings) / len(SOFT_SKILLS_LIST))
        soft_skills_score = round(min(100.0, (avg_soft / 5.0) * 85.0 + coverage * 15.0), 1)
    else:
        soft_skills_score = 0.0

    category_scores = {
        "technical_skills": technical_score,
        "academic_performance": academic_score,
        "projects": projects_score,
        "internships": internships_score,
        "certifications": certifications_score,
        "soft_skills": soft_skills_score,
    }

    overall_score = round(
        sum(category_scores[k] * READINESS_WEIGHTS[k] for k in READINESS_WEIGHTS),
        1,
    )
    readiness_level = get_readiness_level(overall_score)

    # Identify Strengths & Areas Requiring Improvement
    labels = {
        "technical_skills": "Technical Skills",
        "academic_performance": "Academic Performance",
        "projects": "Hands-On Projects",
        "internships": "Internship Experience",
        "certifications": "Industry Certifications",
        "soft_skills": "Soft & Core Professional Skills",
    }

    strengths = []
    improvements = []
    sorted_cats = sorted(category_scores.items(), key=lambda x: x[1], reverse=True)
    for key, val in sorted_cats:
        if val >= 70.0:
            strengths.append(f"Strong {labels[key]} ({val:.0f}/100)")
        elif val < 60.0:
            improvements.append(f"Strengthen {labels[key]} (currently {val:.0f}/100)")

    # Add skill-specific highlights
    top_skills = sorted(skills_list, key=lambda x: x.get("proficiency", 0), reverse=True)[:3]
    if top_skills:
        skill_names = ", ".join(s["name"] for s in top_skills if s.get("proficiency", 0) >= 4)
        if skill_names:
            strengths.append(f"High proficiency in {skill_names}")

    if not strengths:
        strengths.append("Active foundation — keep building technical depth and practical projects")
    if not improvements:
        improvements.append("Maintain momentum with advanced system-level projects and mock interviews")

    return {
        "overall_score": overall_score,
        "readiness_level": readiness_level,
        "category_scores": category_scores,
        "weights": {k: int(v * 100) for k, v in READINESS_WEIGHTS.items()},
        "strengths": strengths[:4],
        "areas_for_improvement": improvements[:4],
    }


def analyze_skill_gaps(role_title: str, student_skill_map: dict[str, int]) -> dict:
    """
    Compares student's skill proficiencies against target role's required skills.
    Returns structured existing, needs_improvement, and missing gaps with priority and resources.
    """
    role = ROLE_BY_TITLE.get(role_title)
    if not role:
        raise ValueError(f"Unknown career role: {role_title}")

    normalized_student_skills = {k.lower(): (k, int(v)) for k, v in student_skill_map.items()}
    gaps = []
    existing_skills = []
    missing_skills = []
    needs_improvement_skills = []

    for req in role["required_technical_skills"]:
        skill_name = req["name"]
        target = int(req.get("target_proficiency", 4))
        base_priority = req.get("priority", "Medium Priority")
        matched = normalized_student_skills.get(skill_name.lower())
        current_prof = matched[1] if matched else 0

        res_info = SKILL_RESOURCES.get(
            skill_name,
            {
                "duration": "2 weeks",
                "resources": [
                    {
                        "title": f"{skill_name} Official Documentation & Practice",
                        "url": f"https://roadmap.sh",
                        "provider": "Roadmap.sh",
                    }
                ],
            },
        )

        if current_prof >= target:
            status = "existing"
            priority = "Low Priority"
            duration = "Maintain"
            existing_skills.append(skill_name)
        elif current_prof >= 2:
            status = "needs_improvement"
            priority = "Medium Priority" if base_priority != "High Priority" else "High Priority"
            duration = res_info["duration"]
            existing_skills.append(skill_name)
            needs_improvement_skills.append(skill_name)
        else:
            status = "missing"
            priority = base_priority
            duration = res_info["duration"]
            missing_skills.append(skill_name)

        gaps.append(
            {
                "role_title": role_title,
                "skill_name": skill_name,
                "status": status,
                "current_proficiency": current_prof,
                "target_proficiency": target,
                "priority": priority,
                "estimated_duration": duration,
                "recommended_resources": res_info["resources"],
            }
        )

    # Sort missing & needs_improvement before already-existing, high priority first
    priority_order = {"High Priority": 0, "Medium Priority": 1, "Low Priority": 2}
    status_order = {"missing": 0, "needs_improvement": 1, "existing": 2}
    gaps.sort(key=lambda g: (status_order[g["status"]], priority_order.get(g["priority"], 2)))

    return {
        "role_title": role_title,
        "existing_skills": existing_skills,
        "needs_improvement_skills": needs_improvement_skills,
        "missing_skills": missing_skills,
        "gaps": gaps,
    }


def generate_learning_roadmap_tasks(
    role_title: str,
    skill_gaps: list[dict],
    projects_count: int = 0,
) -> list[dict]:
    """
    Generates an actionable 5-phase learning roadmap tailored to the student's missing
    and needs-improvement skills for the target role.
    """
    role = ROLE_BY_TITLE.get(role_title)
    if not role:
        raise ValueError(f"Unknown career role: {role_title}")

    actionable_gaps = [g for g in skill_gaps if g["status"] in ("missing", "needs_improvement")]
    high_gaps = [g for g in actionable_gaps if g["priority"] == "High Priority"]
    med_gaps = [g for g in actionable_gaps if g["priority"] == "Medium Priority"]
    low_gaps = [g for g in actionable_gaps if g["priority"] == "Low Priority"]

    tasks = []
    order_idx = 1
    week_cursor = 1

    # Phase 1 – Foundation
    phase1_label = "Phase 1 – Foundation"
    foundation_targets = high_gaps[:2] if high_gaps else actionable_gaps[:2]
    if foundation_targets:
        for gap in foundation_targets:
            skill_name = gap["skill_name"]
            action_verb = "Master core fundamentals of" if gap["status"] == "missing" else "Bridge proficiency gaps in"
            tasks.append(
                {
                    "phase": phase1_label,
                    "phase_number": 1,
                    "order_index": order_idx,
                    "topic": f"{action_verb} {skill_name}",
                    "description": f"Build proficiency in {skill_name} from level {gap['current_proficiency']}/5 to {gap['target_proficiency']}/5 through structured exercises and hands-on syntax drills.",
                    "priority": gap["priority"],
                    "estimated_duration": gap["estimated_duration"],
                    "week_number": week_cursor,
                    "resources": gap["recommended_resources"],
                }
            )
            order_idx += 1
            week_cursor += 2
    else:
        tasks.append(
            {
                "phase": phase1_label,
                "phase_number": 1,
                "order_index": order_idx,
                "topic": f"Consolidate Core {role_title} Foundations",
                "description": "Review foundational patterns, clean code standards, and core tooling required for production readiness.",
                "priority": "Medium Priority",
                "estimated_duration": "1 week",
                "week_number": week_cursor,
                "resources": [{"title": "Roadmap.sh Developer Guides", "url": "https://roadmap.sh", "provider": "Roadmap.sh"}],
            }
        )
        order_idx += 1
        week_cursor += 1

    # Phase 2 – Intermediate Skills
    phase2_label = "Phase 2 – Intermediate Skills"
    intermediate_targets = high_gaps[2:] + med_gaps[:2]
    if not intermediate_targets and len(actionable_gaps) > 2:
        intermediate_targets = actionable_gaps[2:4]
    if intermediate_targets:
        for gap in intermediate_targets:
            skill_name = gap["skill_name"]
            tasks.append(
                {
                    "phase": phase2_label,
                    "phase_number": 2,
                    "order_index": order_idx,
                    "topic": f"Applied {skill_name} Workflows",
                    "description": f"Apply {skill_name} in realistic mini-modules and integration workflows targeting level {gap['target_proficiency']}/5.",
                    "priority": gap["priority"],
                    "estimated_duration": gap["estimated_duration"],
                    "week_number": week_cursor,
                    "resources": gap["recommended_resources"],
                }
            )
            order_idx += 1
            week_cursor += 2
    else:
        tasks.append(
            {
                "phase": phase2_label,
                "phase_number": 2,
                "order_index": order_idx,
                "topic": f"Intermediate {role_title} Tooling & Workflows",
                "description": f"Deepen fluency across standard industry tools: {', '.join(role['common_tools'][:4])}.",
                "priority": "Medium Priority",
                "estimated_duration": "2 weeks",
                "week_number": week_cursor,
                "resources": [{"title": "Full Stack & Engineering Labs", "url": "https://roadmap.sh", "provider": "Roadmap.sh"}],
            }
        )
        order_idx += 1
        week_cursor += 2

    # Phase 3 – Advanced Skills
    phase3_label = "Phase 3 – Advanced Skills"
    advanced_targets = med_gaps[2:] + low_gaps
    if advanced_targets:
        for gap in advanced_targets[:2]:
            skill_name = gap["skill_name"]
            tasks.append(
                {
                    "phase": phase3_label,
                    "phase_number": 3,
                    "order_index": order_idx,
                    "topic": f"Production-Grade {skill_name} & Optimization",
                    "description": f"Develop deeper fluency in {skill_name} including best practices, edge cases, and performance tuning.",
                    "priority": gap["priority"],
                    "estimated_duration": gap["estimated_duration"],
                    "week_number": week_cursor,
                    "resources": gap["recommended_resources"],
                }
            )
            order_idx += 1
            week_cursor += 2
    else:
        tasks.append(
            {
                "phase": phase3_label,
                "phase_number": 3,
                "order_index": order_idx,
                "topic": f"Architecture, Scalability & Best Practices for {role_title}",
                "description": "Focus on testing, observability, clean architecture, and performance benchmarking.",
                "priority": "Medium Priority",
                "estimated_duration": "2 weeks",
                "week_number": week_cursor,
                "resources": [{"title": "System Design Primer", "url": "https://github.com/donnemartin/system-design-primer", "provider": "GitHub"}],
            }
        )
        order_idx += 1
        week_cursor += 2

    # Phase 4 – Practical Projects
    phase4_label = "Phase 4 – Practical Projects"
    suggested_projects = role.get("suggested_projects", [])
    proj_needed = 2 if projects_count < 2 else 1
    for idx, proj_title in enumerate(suggested_projects[:2]):
        priority = "High Priority" if idx < proj_needed else "Medium Priority"
        tasks.append(
            {
                "phase": phase4_label,
                "phase_number": 4,
                "order_index": order_idx,
                "topic": f"Capstone Project {idx + 1}: {proj_title}",
                "description": f"Build, document on GitHub with a clear README, and deploy/demo this {role_title} portfolio project using {', '.join(role['common_tools'][:4])}.",
                "priority": priority,
                "estimated_duration": "2 weeks",
                "week_number": week_cursor,
                "resources": [
                    {"title": "GitHub Portfolio README Guide", "url": "https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/about-readmes", "provider": "GitHub"},
                ],
            }
        )
        order_idx += 1
        week_cursor += 2

    # Phase 5 – Interview Preparation
    phase5_label = "Phase 5 – Interview Preparation"
    for idx, topic in enumerate(role.get("interview_topics", [])[:3]):
        tasks.append(
            {
                "phase": phase5_label,
                "phase_number": 5,
                "order_index": order_idx,
                "topic": f"Interview Prep: {topic}",
                "description": f"Practice timed problem solving, whiteboard explanations, and STAR behavioral stories tailored to {role_title} interviews.",
                "priority": "High Priority" if idx == 0 else "Medium Priority",
                "estimated_duration": "1 week",
                "week_number": week_cursor,
                "resources": [
                    {"title": "Tech Interview Handbook", "url": "https://www.techinterviewhandbook.org/", "provider": "Tech Interview Handbook"},
                    {"title": "Pramp Peer Mock Interviews", "url": "https://www.pramp.com/", "provider": "Pramp"},
                ],
            }
        )
        order_idx += 1
        week_cursor += 1

    return tasks
