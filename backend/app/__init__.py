import os
from flask import Flask, jsonify
from flask_cors import CORS
from sqlalchemy import event
from sqlalchemy.engine import Engine

from app.config import Config
from app.extensions import db
from app.ml.catalog import CAREER_ROLES_CATALOG, DEFAULT_ASSESSMENT_SKILLS
from app.ml.predictor import get_model_artifact


@event.listens_for(Engine, "connect")
def _set_sqlite_pragma(dbapi_connection, _connection_record):
    try:
        cursor = dbapi_connection.cursor()
        cursor.execute("PRAGMA foreign_keys=ON")
        cursor.close()
    except Exception:
        pass


def seed_reference_catalog():
    """Idempotently ensures canonical Skills and CareerRoles exist in the database."""
    from app.models import CareerRole, Skill

    for name, category in DEFAULT_ASSESSMENT_SKILLS:
        existing = Skill.query.filter(db.func.lower(Skill.name) == name.lower()).first()
        if not existing:
            db.session.add(Skill(name=name, category=category, is_custom=False))

    for role_data in CAREER_ROLES_CATALOG:
        existing_role = CareerRole.query.filter_by(slug=role_data["slug"]).first()
        if not existing_role:
            db.session.add(
                CareerRole(
                    slug=role_data["slug"],
                    title=role_data["title"],
                    overview=role_data["overview"],
                    required_technical_skills=role_data["required_technical_skills"],
                    required_soft_skills=role_data["required_soft_skills"],
                    common_tools=role_data["common_tools"],
                    responsibilities=role_data["responsibilities"],
                    suggested_projects=role_data["suggested_projects"],
                    interview_topics=role_data["interview_topics"],
                    avg_entry_salary_range=role_data["avg_entry_salary_range"],
                    demand_level=role_data["demand_level"],
                )
            )
    db.session.commit()


def create_app(config_class=Config):
    flask_app = Flask(__name__)
    flask_app.config.from_object(config_class)

    CORS(
        flask_app,
        resources={r"/api/*": {"origins": flask_app.config["CORS_ORIGINS"]}},
        supports_credentials=True,
    )

    db.init_app(flask_app)

    from app.blueprints.admin import admin_bp
    from app.blueprints.assessment import assessment_bp
    from app.blueprints.auth import auth_bp
    from app.blueprints.careers import careers_bp
    from app.blueprints.dashboard import dashboard_bp
    from app.blueprints.roadmap import roadmap_bp
    from app.blueprints.skill_gap import skill_gap_bp
    from app.blueprints.student import student_bp

    flask_app.register_blueprint(auth_bp)
    flask_app.register_blueprint(student_bp)
    flask_app.register_blueprint(assessment_bp)
    flask_app.register_blueprint(careers_bp)
    flask_app.register_blueprint(skill_gap_bp)
    flask_app.register_blueprint(roadmap_bp)
    flask_app.register_blueprint(dashboard_bp)
    flask_app.register_blueprint(admin_bp)

    @flask_app.route("/api/health", methods=["GET"])
    def health():
        return jsonify({"status": "ok", "service": "AI Career Readiness Analyser API"})

    @flask_app.errorhandler(404)
    def not_found(_err):
        return jsonify({"error": "Requested resource not found"}), 404

    @flask_app.errorhandler(405)
    def method_not_allowed(_err):
        return jsonify({"error": "HTTP method not allowed"}), 405

    @flask_app.errorhandler(500)
    def internal_error(_err):
        db.session.rollback()
        return jsonify({"error": "Internal server error"}), 500

    with flask_app.app_context():
        from app import models  # noqa: F401
        from app.seed import seed_demo_data

        db.create_all()
        seed_reference_catalog()
        get_model_artifact(flask_app.config.get("MODEL_PATH"))

        if os.environ.get("VERCEL") or os.environ.get("AUTO_SEED_DEMO") == "true":
            seed_demo_data()

    return flask_app
