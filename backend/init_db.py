"""Database initialization and realistic sample dataset seeding script."""

from datetime import datetime, timedelta, timezone
from app import create_app, seed_reference_catalog
from app.extensions import db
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
    User,
)
from app.utils.auth_utils import hash_password
from app.utils.scoring import (
    analyze_skill_gaps,
    calculate_readiness_score,
    generate_learning_roadmap_tasks,
)


def _create_full_assessment(
    user: User,
    degree: str,
    department: str,
    current_year: int,
    graduation_year: int,
    cgpa: float,
    academic_performance: str,
    career_interests: list[str],
    skills_list: list[dict],
    projects_list: list[dict],
    internships_list: list[dict],
    certs_list: list[dict],
    soft_skills_list: list[dict],
    created_at: datetime,
    complete_roadmap_tasks: int = 0,
):
    assessment = CareerAssessment(
        user_id=user.id,
        status="completed",
        current_step=6,
        degree=degree,
        department=department,
        current_year=current_year,
        graduation_year=graduation_year,
        cgpa=cgpa,
        academic_performance=academic_performance,
        career_interests=career_interests,
        created_at=created_at,
        updated_at=created_at,
    )
    db.session.add(assessment)
    db.session.flush()

    for s in skills_list:
        skill_obj = Skill.query.filter(db.func.lower(Skill.name) == s["name"].lower()).first()
        if not skill_obj:
            skill_obj = Skill(name=s["name"], category=s.get("category", "Custom"), is_custom=True)
            db.session.add(skill_obj)
            db.session.flush()
        db.session.add(
            StudentSkill(
                assessment_id=assessment.id,
                user_id=user.id,
                skill_id=skill_obj.id,
                proficiency=s["proficiency"],
                created_at=created_at,
            )
        )

    for p in projects_list:
        db.session.add(Project(assessment_id=assessment.id, user_id=user.id, created_at=created_at, **p))
    for i in internships_list:
        db.session.add(Internship(assessment_id=assessment.id, user_id=user.id, created_at=created_at, **i))
    for c in certs_list:
        db.session.add(Certification(assessment_id=assessment.id, user_id=user.id, created_at=created_at, **c))
    for ss in soft_skills_list:
        db.session.add(SoftSkill(assessment_id=assessment.id, user_id=user.id, created_at=created_at, **ss))

    readiness = calculate_readiness_score(
        skills_list=skills_list,
        cgpa=cgpa,
        academic_performance=academic_performance,
        projects=projects_list,
        internships=internships_list,
        certifications=certs_list,
        soft_skills=soft_skills_list,
    )
    assessment.overall_readiness_score = readiness["overall_score"]
    assessment.readiness_level = readiness["readiness_level"]
    assessment.category_scores = readiness["category_scores"]
    assessment.strengths = readiness["strengths"]
    assessment.areas_for_improvement = readiness["areas_for_improvement"]

    pred_result = predict_careers(
        skills_list=skills_list,
        soft_skills_list=soft_skills_list,
        cgpa=cgpa,
        current_year=current_year,
        projects=projects_list,
        internships=internships_list,
        certifications=certs_list,
        career_interests=career_interests,
        top_n=5,
    )
    top_5 = pred_result["top_predictions"]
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
                created_at=created_at,
            )
        )

    skill_map = {s["name"]: s["proficiency"] for s in skills_list}
    top_role_gaps = []
    for idx, pred in enumerate(top_5):
        gap_res = analyze_skill_gaps(pred["role_title"], skill_map)
        for g in gap_res["gaps"]:
            db.session.add(
                SkillGap(
                    assessment_id=assessment.id,
                    user_id=user.id,
                    role_title=pred["role_title"],
                    skill_name=g["skill_name"],
                    status=g["status"],
                    current_proficiency=g["current_proficiency"],
                    target_proficiency=g["target_proficiency"],
                    priority=g["priority"],
                    estimated_duration=g["estimated_duration"],
                    recommended_resources=g["recommended_resources"],
                    created_at=created_at,
                )
            )
        if idx == 0:
            top_role_gaps = gap_res["gaps"]

    top_role = top_5[0]["role_title"]
    roadmap = LearningRoadmap(
        user_id=user.id,
        assessment_id=assessment.id,
        role_title=top_role,
        learning_goal=f"Become placement-ready for {top_role} interviews",
        weekly_hours_target=12,
        created_at=created_at,
        updated_at=created_at,
    )
    db.session.add(roadmap)
    db.session.flush()

    tasks = generate_learning_roadmap_tasks(top_role, top_role_gaps, len(projects_list))
    for idx, task_data in enumerate(tasks):
        completed = idx < complete_roadmap_tasks
        db.session.add(
            RoadmapTask(
                roadmap_id=roadmap.id,
                is_completed=completed,
                completed_at=created_at + timedelta(days=idx + 1) if completed else None,
                **task_data,
            )
        )
    db.session.flush()
    roadmap.recalculate_progress()

    db.session.add(
        AssessmentHistory(
            user_id=user.id,
            assessment_id=assessment.id,
            readiness_score=readiness["overall_score"],
            readiness_level=readiness["readiness_level"],
            top_predicted_role=top_role,
            top_match_percentage=top_5[0]["match_percentage"],
            category_scores=readiness["category_scores"],
            top_predictions_snapshot=[
                {
                    "role_title": p["role_title"],
                    "match_percentage": p["match_percentage"],
                    "prediction_confidence": p["prediction_confidence"],
                }
                for p in top_5
            ],
            missing_skills_count=len(top_5[0]["missing_skills"]),
            created_at=created_at,
        )
    )


def init_and_seed(reset: bool = False):
    app = create_app()
    with app.app_context():
        if reset:
            db.drop_all()
            db.create_all()
            seed_reference_catalog()

        if User.query.count() > 0:
            print("Database already contains users; skipping seed.")
            return

        now = datetime.now(timezone.utc)

        # 1. Admin User
        admin = User(
            full_name="Dr. Kavita Rao",
            email="admin@careeranalyser.ai",
            password_hash=hash_password("Admin@123"),
            role="admin",
            last_login_at=now,
        )
        db.session.add(admin)

        # 2. Student 1: Ananya Sharma (Data Analytics & Data Science progression over 2 assessments)
        ananya = User(
            full_name="Ananya Sharma",
            email="ananya.sharma@college.edu",
            password_hash=hash_password("Student@123"),
            role="student",
            last_login_at=now - timedelta(hours=2),
        )
        db.session.add(ananya)
        db.session.flush()
        db.session.add(
            StudentProfile(
                user_id=ananya.id,
                college_name="National Institute of Technology",
                degree="B.Tech",
                department="Computer Science & Data Engineering",
                current_year=4,
                graduation_year=2027,
                cgpa=8.6,
                academic_performance="First Class with Distinction",
                bio="Final-year CS undergraduate passionate about data analytics, Python automation, and product experimentation.",
                github_url="https://github.com/ananya-sharma-dev",
                linkedin_url="https://linkedin.com/in/ananya-sharma",
                career_interests=["Data Analyst", "Data Scientist", "Business Analyst"],
            )
        )

        # Earlier assessment (45 days ago)
        _create_full_assessment(
            user=ananya,
            degree="B.Tech",
            department="Computer Science & Data Engineering",
            current_year=3,
            graduation_year=2027,
            cgpa=8.3,
            academic_performance="First Class",
            career_interests=["Data Analyst", "Business Analyst"],
            skills_list=[
                {"name": "Python", "category": "Programming", "proficiency": 3},
                {"name": "SQL", "category": "Data Analytics", "proficiency": 3},
                {"name": "Excel", "category": "Data Analytics", "proficiency": 3},
                {"name": "Pandas", "category": "Data Analytics", "proficiency": 2},
                {"name": "HTML", "category": "Web Development", "proficiency": 3},
                {"name": "Git", "category": "Cloud & DevOps", "proficiency": 2},
            ],
            projects_list=[
                {
                    "title": "Sales Operations Tracker",
                    "description": "Cleaned monthly CSV sales ledgers with Pandas and summarized regional revenue KPIs.",
                    "technologies": ["Python", "Pandas", "Excel"],
                    "complexity": "Beginner",
                    "completion_status": "Completed",
                    "github_url": "https://github.com/ananya-sharma-dev/sales-tracker",
                }
            ],
            internships_list=[],
            certs_list=[
                {"title": "SQL Fundamentals", "issuing_organisation": "Mode Analytics", "year_obtained": 2026}
            ],
            soft_skills_list=[
                {"name": "Communication", "rating": 4},
                {"name": "Problem-solving", "rating": 4},
                {"name": "Critical thinking", "rating": 3},
                {"name": "Teamwork", "rating": 4},
                {"name": "Leadership", "rating": 3},
                {"name": "Adaptability", "rating": 4},
                {"name": "Time management", "rating": 3},
            ],
            created_at=now - timedelta(days=45),
            complete_roadmap_tasks=5,
        )

        # Latest assessment (2 days ago) - matches Section 7 example cleanly (Python, SQL, Excel, Pandas existing; Power BI, Tableau, Statistics, Data Storytelling missing/weak!)
        _create_full_assessment(
            user=ananya,
            degree="B.Tech",
            department="Computer Science & Data Engineering",
            current_year=4,
            graduation_year=2027,
            cgpa=8.6,
            academic_performance="First Class with Distinction",
            career_interests=["Data Analyst", "Data Scientist", "Business Analyst"],
            skills_list=[
                {"name": "Python", "category": "Programming", "proficiency": 4},
                {"name": "SQL", "category": "Data Analytics", "proficiency": 4},
                {"name": "Excel", "category": "Data Analytics", "proficiency": 4},
                {"name": "Pandas", "category": "Data Analytics", "proficiency": 4},
                {"name": "Scikit-learn", "category": "AI/ML", "proficiency": 3},
                {"name": "PostgreSQL", "category": "Database", "proficiency": 3},
                {"name": "Git", "category": "Cloud & DevOps", "proficiency": 4},
                {"name": "GitHub", "category": "Cloud & DevOps", "proficiency": 4},
                {"name": "Power BI", "category": "Data Analytics", "proficiency": 1},
            ],
            projects_list=[
                {
                    "title": "E-Commerce Customer Retention & Cohort Engine",
                    "description": "Built SQL cohort retention queries and Python RFM segmentation across 120k transactions.",
                    "technologies": ["Python", "SQL", "Pandas", "PostgreSQL"],
                    "complexity": "Advanced",
                    "completion_status": "Completed",
                    "github_url": "https://github.com/ananya-sharma-dev/cohort-engine",
                    "live_demo_url": "https://cohort-demo.example.com",
                },
                {
                    "title": "Campus Placement Outcomes Analyzer",
                    "description": "Automated placement trend extraction and regression forecasting using Scikit-learn.",
                    "technologies": ["Python", "Pandas", "Scikit-learn", "Excel"],
                    "complexity": "Intermediate",
                    "completion_status": "Completed",
                    "github_url": "https://github.com/ananya-sharma-dev/placement-analyzer",
                },
            ],
            internships_list=[
                {
                    "has_experience": True,
                    "company_name": "FinPulse Analytics",
                    "duration_months": 3.0,
                    "domain": "Data Analytics",
                    "role_title": "Data Analyst Intern",
                }
            ],
            certs_list=[
                {"title": "Google Data Analytics Certificate", "issuing_organisation": "Coursera / Google", "year_obtained": 2026},
                {"title": "Intermediate SQL for Data Scientists", "issuing_organisation": "DataCamp", "year_obtained": 2026},
            ],
            soft_skills_list=[
                {"name": "Communication", "rating": 4},
                {"name": "Problem-solving", "rating": 5},
                {"name": "Critical thinking", "rating": 4},
                {"name": "Teamwork", "rating": 4},
                {"name": "Leadership", "rating": 4},
                {"name": "Adaptability", "rating": 4},
                {"name": "Time management", "rating": 4},
            ],
            created_at=now - timedelta(days=2),
            complete_roadmap_tasks=3,
        )

        # 3. Student 2: Rohan Verma (Full Stack Developer)
        rohan = User(
            full_name="Rohan Verma",
            email="rohan.verma@college.edu",
            password_hash=hash_password("Student@123"),
            role="student",
            last_login_at=now - timedelta(days=1),
        )
        db.session.add(rohan)
        db.session.flush()
        db.session.add(
            StudentProfile(
                user_id=rohan.id,
                college_name="Vellore Institute of Technology",
                degree="B.Tech",
                department="Information Technology",
                current_year=4,
                graduation_year=2027,
                cgpa=8.1,
                academic_performance="First Class",
                career_interests=["Full Stack Developer", "Backend Developer", "Cloud Engineer"],
            )
        )
        _create_full_assessment(
            user=rohan,
            degree="B.Tech",
            department="Information Technology",
            current_year=4,
            graduation_year=2027,
            cgpa=8.1,
            academic_performance="First Class",
            career_interests=["Full Stack Developer", "Backend Developer"],
            skills_list=[
                {"name": "JavaScript", "category": "Programming", "proficiency": 5},
                {"name": "TypeScript", "category": "Programming", "proficiency": 4},
                {"name": "React", "category": "Web Development", "proficiency": 4},
                {"name": "Node.js", "category": "Web Development", "proficiency": 4},
                {"name": "HTML", "category": "Web Development", "proficiency": 5},
                {"name": "CSS", "category": "Web Development", "proficiency": 4},
                {"name": "REST APIs", "category": "Web Development", "proficiency": 4},
                {"name": "MongoDB", "category": "Database", "proficiency": 4},
                {"name": "PostgreSQL", "category": "Database", "proficiency": 3},
                {"name": "Docker", "category": "Cloud & DevOps", "proficiency": 3},
                {"name": "Git", "category": "Cloud & DevOps", "proficiency": 4},
            ],
            projects_list=[
                {
                    "title": "DevCollab Real-Time Issue Tracker",
                    "description": "Linear-inspired collaborative sprint board built with React, Node.js, and PostgreSQL.",
                    "technologies": ["React", "TypeScript", "Node.js", "PostgreSQL"],
                    "complexity": "Advanced",
                    "completion_status": "Completed",
                    "github_url": "https://github.com/rohan-v/devcollab",
                    "live_demo_url": "https://devcollab.example.com",
                }
            ],
            internships_list=[
                {
                    "has_experience": True,
                    "company_name": "CloudScale Labs",
                    "duration_months": 2.0,
                    "domain": "Full Stack Web Development",
                    "role_title": "Software Engineering Intern",
                }
            ],
            certs_list=[
                {"title": "Full Stack Open", "issuing_organisation": "University of Helsinki", "year_obtained": 2026}
            ],
            soft_skills_list=[
                {"name": "Communication", "rating": 4},
                {"name": "Problem-solving", "rating": 4},
                {"name": "Critical thinking", "rating": 4},
                {"name": "Teamwork", "rating": 5},
                {"name": "Leadership", "rating": 3},
                {"name": "Adaptability", "rating": 4},
                {"name": "Time management", "rating": 4},
            ],
            created_at=now - timedelta(days=5),
            complete_roadmap_tasks=4,
        )

        # 4. Student 3: Meera Nair (AI/ML Developing student)
        meera = User(
            full_name="Meera Nair",
            email="meera.nair@college.edu",
            password_hash=hash_password("Student@123"),
            role="student",
            last_login_at=now - timedelta(days=3),
        )
        db.session.add(meera)
        db.session.flush()
        db.session.add(
            StudentProfile(
                user_id=meera.id,
                college_name="Anna University",
                degree="B.E.",
                department="Artificial Intelligence & Machine Learning",
                current_year=3,
                graduation_year=2028,
                cgpa=7.8,
                academic_performance="First Class",
                career_interests=["AI/ML Engineer", "Data Scientist"],
            )
        )
        _create_full_assessment(
            user=meera,
            degree="B.E.",
            department="Artificial Intelligence & Machine Learning",
            current_year=3,
            graduation_year=2028,
            cgpa=7.8,
            academic_performance="First Class",
            career_interests=["AI/ML Engineer", "Data Scientist"],
            skills_list=[
                {"name": "Python", "category": "Programming", "proficiency": 4},
                {"name": "Machine Learning", "category": "AI/ML", "proficiency": 3},
                {"name": "Scikit-learn", "category": "AI/ML", "proficiency": 3},
                {"name": "Pandas", "category": "Data Analytics", "proficiency": 3},
                {"name": "Flask", "category": "Web Development", "proficiency": 3},
                {"name": "Git", "category": "Cloud & DevOps", "proficiency": 3},
            ],
            projects_list=[
                {
                    "title": "Resume Keyword Classifier",
                    "description": "TF-IDF and logistic regression classifier built in Python.",
                    "technologies": ["Python", "Scikit-learn", "Flask"],
                    "complexity": "Intermediate",
                    "completion_status": "In Progress",
                }
            ],
            internships_list=[],
            certs_list=[],
            soft_skills_list=[
                {"name": "Communication", "rating": 3},
                {"name": "Problem-solving", "rating": 4},
                {"name": "Critical thinking", "rating": 4},
                {"name": "Teamwork", "rating": 4},
                {"name": "Leadership", "rating": 3},
                {"name": "Adaptability", "rating": 4},
                {"name": "Time management", "rating": 3},
            ],
            created_at=now - timedelta(days=7),
            complete_roadmap_tasks=1,
        )

        db.session.commit()
        print("Database initialized and seeded with realistic sample student & admin data.")


if __name__ == "__main__":
    init_and_seed(reset=True)
