from datetime import datetime, timezone
from app.extensions import db


def utcnow():
    return datetime.now(timezone.utc)


class User(db.Model):
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    full_name = db.Column(db.String(120), nullable=False)
    email = db.Column(db.String(180), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(256), nullable=False)
    role = db.Column(db.String(20), nullable=False, default="student")  # 'student' | 'admin'
    is_active = db.Column(db.Boolean, nullable=False, default=True)
    last_login_at = db.Column(db.DateTime(timezone=True), nullable=True)
    created_at = db.Column(db.DateTime(timezone=True), nullable=False, default=utcnow)
    updated_at = db.Column(db.DateTime(timezone=True), nullable=False, default=utcnow, onupdate=utcnow)

    profile = db.relationship("StudentProfile", back_populates="user", uselist=False, cascade="all, delete-orphan")
    assessments = db.relationship("CareerAssessment", back_populates="user", cascade="all, delete-orphan")
    roadmaps = db.relationship("LearningRoadmap", back_populates="user", cascade="all, delete-orphan")
    history_entries = db.relationship("AssessmentHistory", back_populates="user", cascade="all, delete-orphan")

    def to_dict(self):
        return {
            "id": self.id,
            "full_name": self.full_name,
            "email": self.email,
            "role": self.role,
            "is_active": self.is_active,
            "last_login_at": self.last_login_at.isoformat() if self.last_login_at else None,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }


class StudentProfile(db.Model):
    __tablename__ = "student_profiles"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id", ondelete="CASCADE"), unique=True, nullable=False)
    college_name = db.Column(db.String(180), nullable=False, default="")
    degree = db.Column(db.String(80), nullable=False, default="")
    department = db.Column(db.String(120), nullable=False, default="")
    current_year = db.Column(db.Integer, nullable=False, default=3)
    graduation_year = db.Column(db.Integer, nullable=False, default=2027)
    cgpa = db.Column(db.Float, nullable=True)
    academic_performance = db.Column(db.String(60), nullable=True)  # e.g., Distinction, First Class
    bio = db.Column(db.Text, nullable=True)
    linkedin_url = db.Column(db.String(255), nullable=True)
    github_url = db.Column(db.String(255), nullable=True)
    career_interests = db.Column(db.JSON, nullable=False, default=list)
    created_at = db.Column(db.DateTime(timezone=True), nullable=False, default=utcnow)
    updated_at = db.Column(db.DateTime(timezone=True), nullable=False, default=utcnow, onupdate=utcnow)

    user = db.relationship("User", back_populates="profile")

    def to_dict(self):
        return {
            "id": self.id,
            "user_id": self.user_id,
            "full_name": self.user.full_name if self.user else None,
            "email": self.user.email if self.user else None,
            "college_name": self.college_name,
            "degree": self.degree,
            "department": self.department,
            "current_year": self.current_year,
            "graduation_year": self.graduation_year,
            "cgpa": self.cgpa,
            "academic_performance": self.academic_performance,
            "bio": self.bio,
            "linkedin_url": self.linkedin_url,
            "github_url": self.github_url,
            "career_interests": self.career_interests or [],
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }


class Skill(db.Model):
    __tablename__ = "skills"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), unique=True, nullable=False, index=True)
    category = db.Column(db.String(80), nullable=False, index=True)
    is_custom = db.Column(db.Boolean, nullable=False, default=False)
    description = db.Column(db.String(255), nullable=True)
    created_at = db.Column(db.DateTime(timezone=True), nullable=False, default=utcnow)

    def to_dict(self):
        return {
            "id": self.id,
            "name": self.name,
            "category": self.category,
            "is_custom": self.is_custom,
            "description": self.description,
        }


class CareerRole(db.Model):
    __tablename__ = "career_roles"

    id = db.Column(db.Integer, primary_key=True)
    slug = db.Column(db.String(80), unique=True, nullable=False, index=True)
    title = db.Column(db.String(120), unique=True, nullable=False)
    overview = db.Column(db.Text, nullable=False)
    required_technical_skills = db.Column(db.JSON, nullable=False, default=list)
    required_soft_skills = db.Column(db.JSON, nullable=False, default=list)
    common_tools = db.Column(db.JSON, nullable=False, default=list)
    responsibilities = db.Column(db.JSON, nullable=False, default=list)
    suggested_projects = db.Column(db.JSON, nullable=False, default=list)
    interview_topics = db.Column(db.JSON, nullable=False, default=list)
    avg_entry_salary_range = db.Column(db.String(80), nullable=True)
    demand_level = db.Column(db.String(40), nullable=False, default="High")
    created_at = db.Column(db.DateTime(timezone=True), nullable=False, default=utcnow)

    def to_dict(self):
        return {
            "id": self.id,
            "slug": self.slug,
            "title": self.title,
            "overview": self.overview,
            "required_technical_skills": self.required_technical_skills or [],
            "required_soft_skills": self.required_soft_skills or [],
            "common_tools": self.common_tools or [],
            "responsibilities": self.responsibilities or [],
            "suggested_projects": self.suggested_projects or [],
            "interview_topics": self.interview_topics or [],
            "avg_entry_salary_range": self.avg_entry_salary_range,
            "demand_level": self.demand_level,
        }


class CareerAssessment(db.Model):
    __tablename__ = "career_assessments"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    status = db.Column(db.String(30), nullable=False, default="completed")  # 'draft' | 'completed'
    current_step = db.Column(db.Integer, nullable=False, default=1)

    # Academic snapshot at assessment time
    degree = db.Column(db.String(80), nullable=False, default="")
    department = db.Column(db.String(120), nullable=False, default="")
    current_year = db.Column(db.Integer, nullable=False, default=3)
    graduation_year = db.Column(db.Integer, nullable=False, default=2027)
    cgpa = db.Column(db.Float, nullable=False, default=7.5)
    academic_performance = db.Column(db.String(60), nullable=False, default="First Class")
    career_interests = db.Column(db.JSON, nullable=False, default=list)

    # Readiness metrics
    overall_readiness_score = db.Column(db.Float, nullable=False, default=0.0)
    readiness_level = db.Column(db.String(40), nullable=False, default="Beginner")
    category_scores = db.Column(db.JSON, nullable=False, default=dict)
    strengths = db.Column(db.JSON, nullable=False, default=list)
    areas_for_improvement = db.Column(db.JSON, nullable=False, default=list)

    created_at = db.Column(db.DateTime(timezone=True), nullable=False, default=utcnow)
    updated_at = db.Column(db.DateTime(timezone=True), nullable=False, default=utcnow, onupdate=utcnow)

    user = db.relationship("User", back_populates="assessments")
    student_skills = db.relationship("StudentSkill", back_populates="assessment", cascade="all, delete-orphan")
    projects = db.relationship("Project", back_populates="assessment", cascade="all, delete-orphan")
    internships = db.relationship("Internship", back_populates="assessment", cascade="all, delete-orphan")
    certifications = db.relationship("Certification", back_populates="assessment", cascade="all, delete-orphan")
    soft_skills = db.relationship("SoftSkill", back_populates="assessment", cascade="all, delete-orphan")
    predictions = db.relationship("CareerPrediction", back_populates="assessment", cascade="all, delete-orphan", order_by="CareerPrediction.rank")
    skill_gaps = db.relationship("SkillGap", back_populates="assessment", cascade="all, delete-orphan")

    def to_dict(self, include_details=True):
        data = {
            "id": self.id,
            "user_id": self.user_id,
            "status": self.status,
            "current_step": self.current_step,
            "degree": self.degree,
            "department": self.department,
            "current_year": self.current_year,
            "graduation_year": self.graduation_year,
            "cgpa": self.cgpa,
            "academic_performance": self.academic_performance,
            "career_interests": self.career_interests or [],
            "overall_readiness_score": round(self.overall_readiness_score, 1),
            "readiness_level": self.readiness_level,
            "category_scores": self.category_scores or {},
            "strengths": self.strengths or [],
            "areas_for_improvement": self.areas_for_improvement or [],
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }
        if include_details:
            data["skills"] = [s.to_dict() for s in self.student_skills]
            data["projects"] = [p.to_dict() for p in self.projects]
            data["internships"] = [i.to_dict() for i in self.internships]
            data["certifications"] = [c.to_dict() for c in self.certifications]
            data["soft_skills"] = [ss.to_dict() for ss in self.soft_skills]
            data["predictions"] = [pr.to_dict() for pr in self.predictions]
        return data


class StudentSkill(db.Model):
    __tablename__ = "student_skills"
    __table_args__ = (
        db.UniqueConstraint("assessment_id", "skill_id", name="uq_assessment_skill"),
    )

    id = db.Column(db.Integer, primary_key=True)
    assessment_id = db.Column(db.Integer, db.ForeignKey("career_assessments.id", ondelete="CASCADE"), nullable=False, index=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    skill_id = db.Column(db.Integer, db.ForeignKey("skills.id", ondelete="CASCADE"), nullable=False)
    proficiency = db.Column(db.Integer, nullable=False, default=3)  # 1-5
    created_at = db.Column(db.DateTime(timezone=True), nullable=False, default=utcnow)

    assessment = db.relationship("CareerAssessment", back_populates="student_skills")
    skill = db.relationship("Skill")

    def to_dict(self):
        return {
            "id": self.id,
            "skill_id": self.skill_id,
            "name": self.skill.name if self.skill else "",
            "category": self.skill.category if self.skill else "Custom",
            "is_custom": self.skill.is_custom if self.skill else False,
            "proficiency": self.proficiency,
        }


class Project(db.Model):
    __tablename__ = "projects"

    id = db.Column(db.Integer, primary_key=True)
    assessment_id = db.Column(db.Integer, db.ForeignKey("career_assessments.id", ondelete="CASCADE"), nullable=False, index=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    title = db.Column(db.String(160), nullable=False)
    description = db.Column(db.Text, nullable=False, default="")
    technologies = db.Column(db.JSON, nullable=False, default=list)
    complexity = db.Column(db.String(40), nullable=False, default="Intermediate")  # Beginner | Intermediate | Advanced
    completion_status = db.Column(db.String(40), nullable=False, default="Completed")  # Completed | In Progress | Planned
    github_url = db.Column(db.String(255), nullable=True)
    live_demo_url = db.Column(db.String(255), nullable=True)
    created_at = db.Column(db.DateTime(timezone=True), nullable=False, default=utcnow)

    assessment = db.relationship("CareerAssessment", back_populates="projects")

    def to_dict(self):
        return {
            "id": self.id,
            "title": self.title,
            "description": self.description,
            "technologies": self.technologies or [],
            "complexity": self.complexity,
            "completion_status": self.completion_status,
            "github_url": self.github_url,
            "live_demo_url": self.live_demo_url,
        }


class Internship(db.Model):
    __tablename__ = "internships"

    id = db.Column(db.Integer, primary_key=True)
    assessment_id = db.Column(db.Integer, db.ForeignKey("career_assessments.id", ondelete="CASCADE"), nullable=False, index=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    has_experience = db.Column(db.Boolean, nullable=False, default=True)
    company_name = db.Column(db.String(160), nullable=False)
    duration_months = db.Column(db.Float, nullable=False, default=2.0)
    domain = db.Column(db.String(120), nullable=False)
    role_title = db.Column(db.String(120), nullable=True)
    created_at = db.Column(db.DateTime(timezone=True), nullable=False, default=utcnow)

    assessment = db.relationship("CareerAssessment", back_populates="internships")

    def to_dict(self):
        return {
            "id": self.id,
            "has_experience": self.has_experience,
            "company_name": self.company_name,
            "duration_months": self.duration_months,
            "domain": self.domain,
            "role_title": self.role_title,
        }


class Certification(db.Model):
    __tablename__ = "certifications"

    id = db.Column(db.Integer, primary_key=True)
    assessment_id = db.Column(db.Integer, db.ForeignKey("career_assessments.id", ondelete="CASCADE"), nullable=False, index=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    title = db.Column(db.String(180), nullable=False)
    issuing_organisation = db.Column(db.String(160), nullable=False)
    year_obtained = db.Column(db.Integer, nullable=True)
    credential_url = db.Column(db.String(255), nullable=True)
    created_at = db.Column(db.DateTime(timezone=True), nullable=False, default=utcnow)

    assessment = db.relationship("CareerAssessment", back_populates="certifications")

    def to_dict(self):
        return {
            "id": self.id,
            "title": self.title,
            "issuing_organisation": self.issuing_organisation,
            "year_obtained": self.year_obtained,
            "credential_url": self.credential_url,
        }


class SoftSkill(db.Model):
    __tablename__ = "soft_skills"
    __table_args__ = (
        db.UniqueConstraint("assessment_id", "name", name="uq_assessment_soft_skill"),
    )

    id = db.Column(db.Integer, primary_key=True)
    assessment_id = db.Column(db.Integer, db.ForeignKey("career_assessments.id", ondelete="CASCADE"), nullable=False, index=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    name = db.Column(db.String(80), nullable=False)
    rating = db.Column(db.Integer, nullable=False, default=3)  # 1-5
    created_at = db.Column(db.DateTime(timezone=True), nullable=False, default=utcnow)

    assessment = db.relationship("CareerAssessment", back_populates="soft_skills")

    def to_dict(self):
        return {
            "id": self.id,
            "name": self.name,
            "rating": self.rating,
        }


class CareerPrediction(db.Model):
    __tablename__ = "career_predictions"

    id = db.Column(db.Integer, primary_key=True)
    assessment_id = db.Column(db.Integer, db.ForeignKey("career_assessments.id", ondelete="CASCADE"), nullable=False, index=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    career_role_id = db.Column(db.Integer, db.ForeignKey("career_roles.id", ondelete="SET NULL"), nullable=True)
    role_title = db.Column(db.String(120), nullable=False)
    rank = db.Column(db.Integer, nullable=False, default=1)
    match_percentage = db.Column(db.Float, nullable=False)
    prediction_confidence = db.Column(db.Float, nullable=False)
    required_skills = db.Column(db.JSON, nullable=False, default=list)
    existing_skills = db.Column(db.JSON, nullable=False, default=list)
    missing_skills = db.Column(db.JSON, nullable=False, default=list)
    explanation = db.Column(db.Text, nullable=False, default="")
    created_at = db.Column(db.DateTime(timezone=True), nullable=False, default=utcnow)

    assessment = db.relationship("CareerAssessment", back_populates="predictions")
    career_role = db.relationship("CareerRole")

    def to_dict(self):
        return {
            "id": self.id,
            "assessment_id": self.assessment_id,
            "career_role_id": self.career_role_id,
            "role_title": self.role_title,
            "rank": self.rank,
            "match_percentage": round(self.match_percentage, 1),
            "prediction_confidence": round(self.prediction_confidence, 1),
            "required_skills": self.required_skills or [],
            "existing_skills": self.existing_skills or [],
            "missing_skills": self.missing_skills or [],
            "explanation": self.explanation,
        }


class SkillGap(db.Model):
    __tablename__ = "skill_gaps"

    id = db.Column(db.Integer, primary_key=True)
    assessment_id = db.Column(db.Integer, db.ForeignKey("career_assessments.id", ondelete="CASCADE"), nullable=False, index=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    role_title = db.Column(db.String(120), nullable=False)
    skill_name = db.Column(db.String(100), nullable=False)
    status = db.Column(db.String(30), nullable=False)  # 'existing' | 'needs_improvement' | 'missing'
    current_proficiency = db.Column(db.Integer, nullable=False, default=0)
    target_proficiency = db.Column(db.Integer, nullable=False, default=4)
    priority = db.Column(db.String(30), nullable=False, default="Medium Priority")  # High | Medium | Low Priority
    estimated_duration = db.Column(db.String(60), nullable=False, default="2 weeks")
    recommended_resources = db.Column(db.JSON, nullable=False, default=list)
    created_at = db.Column(db.DateTime(timezone=True), nullable=False, default=utcnow)

    assessment = db.relationship("CareerAssessment", back_populates="skill_gaps")

    def to_dict(self):
        return {
            "id": self.id,
            "assessment_id": self.assessment_id,
            "role_title": self.role_title,
            "skill_name": self.skill_name,
            "status": self.status,
            "current_proficiency": self.current_proficiency,
            "target_proficiency": self.target_proficiency,
            "priority": self.priority,
            "estimated_duration": self.estimated_duration,
            "recommended_resources": self.recommended_resources or [],
        }


class LearningRoadmap(db.Model):
    __tablename__ = "learning_roadmaps"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    assessment_id = db.Column(db.Integer, db.ForeignKey("career_assessments.id", ondelete="CASCADE"), nullable=False, index=True)
    role_title = db.Column(db.String(120), nullable=False)
    learning_goal = db.Column(db.String(255), nullable=False, default="Become job-ready with portfolio projects and interview mastery")
    weekly_hours_target = db.Column(db.Integer, nullable=False, default=10)
    completion_percentage = db.Column(db.Float, nullable=False, default=0.0)
    created_at = db.Column(db.DateTime(timezone=True), nullable=False, default=utcnow)
    updated_at = db.Column(db.DateTime(timezone=True), nullable=False, default=utcnow, onupdate=utcnow)

    user = db.relationship("User", back_populates="roadmaps")
    tasks = db.relationship("RoadmapTask", back_populates="roadmap", cascade="all, delete-orphan", order_by="RoadmapTask.order_index")

    def recalculate_progress(self):
        if not self.tasks:
            self.completion_percentage = 0.0
            return
        completed = sum(1 for t in self.tasks if t.is_completed)
        self.completion_percentage = round((completed / len(self.tasks)) * 100.0, 1)

    def to_dict(self):
        tasks_list = [t.to_dict() for t in self.tasks]
        completed_count = sum(1 for t in self.tasks if t.is_completed)
        return {
            "id": self.id,
            "user_id": self.user_id,
            "assessment_id": self.assessment_id,
            "role_title": self.role_title,
            "learning_goal": self.learning_goal,
            "weekly_hours_target": self.weekly_hours_target,
            "completion_percentage": round(self.completion_percentage, 1),
            "completed_tasks": completed_count,
            "total_tasks": len(tasks_list),
            "tasks": tasks_list,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }


class RoadmapTask(db.Model):
    __tablename__ = "roadmap_tasks"

    id = db.Column(db.Integer, primary_key=True)
    roadmap_id = db.Column(db.Integer, db.ForeignKey("learning_roadmaps.id", ondelete="CASCADE"), nullable=False, index=True)
    phase = db.Column(db.String(60), nullable=False)  # Phase 1 – Foundation, etc.
    phase_number = db.Column(db.Integer, nullable=False, default=1)
    order_index = db.Column(db.Integer, nullable=False, default=1)
    topic = db.Column(db.String(160), nullable=False)
    description = db.Column(db.Text, nullable=False)
    priority = db.Column(db.String(30), nullable=False, default="High Priority")
    estimated_duration = db.Column(db.String(60), nullable=False, default="1 week")
    week_number = db.Column(db.Integer, nullable=False, default=1)
    resources = db.Column(db.JSON, nullable=False, default=list)
    is_completed = db.Column(db.Boolean, nullable=False, default=False)
    completed_at = db.Column(db.DateTime(timezone=True), nullable=True)
    created_at = db.Column(db.DateTime(timezone=True), nullable=False, default=utcnow)

    roadmap = db.relationship("LearningRoadmap", back_populates="tasks")

    def to_dict(self):
        return {
            "id": self.id,
            "roadmap_id": self.roadmap_id,
            "phase": self.phase,
            "phase_number": self.phase_number,
            "order_index": self.order_index,
            "topic": self.topic,
            "description": self.description,
            "priority": self.priority,
            "estimated_duration": self.estimated_duration,
            "week_number": self.week_number,
            "resources": self.resources or [],
            "is_completed": self.is_completed,
            "completed_at": self.completed_at.isoformat() if self.completed_at else None,
        }


class AssessmentHistory(db.Model):
    __tablename__ = "assessment_history"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    assessment_id = db.Column(db.Integer, db.ForeignKey("career_assessments.id", ondelete="CASCADE"), nullable=False)
    readiness_score = db.Column(db.Float, nullable=False)
    readiness_level = db.Column(db.String(40), nullable=False)
    top_predicted_role = db.Column(db.String(120), nullable=False)
    top_match_percentage = db.Column(db.Float, nullable=False)
    category_scores = db.Column(db.JSON, nullable=False, default=dict)
    top_predictions_snapshot = db.Column(db.JSON, nullable=False, default=list)
    missing_skills_count = db.Column(db.Integer, nullable=False, default=0)
    created_at = db.Column(db.DateTime(timezone=True), nullable=False, default=utcnow)

    user = db.relationship("User", back_populates="history_entries")

    def to_dict(self):
        return {
            "id": self.id,
            "user_id": self.user_id,
            "assessment_id": self.assessment_id,
            "readiness_score": round(self.readiness_score, 1),
            "readiness_level": self.readiness_level,
            "top_predicted_role": self.top_predicted_role,
            "top_match_percentage": round(self.top_match_percentage, 1),
            "category_scores": self.category_scores or {},
            "top_predictions_snapshot": self.top_predictions_snapshot or [],
            "missing_skills_count": self.missing_skills_count,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }
