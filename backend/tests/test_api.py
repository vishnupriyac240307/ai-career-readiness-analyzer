import os
import tempfile
import pytest

from app import create_app
from app.config import Config
from app.extensions import db
from app.models import User
from app.utils.auth_utils import hash_password


class TestConfig(Config):
    TESTING = True
    SQLALCHEMY_DATABASE_URI = "sqlite:///:memory:"


@pytest.fixture
def client():
    # Use a temporary file SQLite db so sessions/connections behave identically to production
    db_fd, db_path = tempfile.mkstemp(suffix=".db")

    class TempTestConfig(Config):
        TESTING = True
        SQLALCHEMY_DATABASE_URI = f"sqlite:///{db_path}"

    app = create_app(TempTestConfig)
    with app.app_context():
        admin = User(
            full_name="Test Admin",
            email="admin@test.edu",
            password_hash=hash_password("Admin@123"),
            role="admin",
        )
        db.session.add(admin)
        db.session.commit()

    with app.test_client() as test_client:
        yield test_client

    os.close(db_fd)
    os.unlink(db_path)


def test_health(client):
    res = client.get("/api/health")
    assert res.status_code == 200
    assert res.get_json()["status"] == "ok"


def test_auth_assessment_prediction_roadmap_and_rbac(client):
    # 1. Register student
    reg_res = client.post(
        "/api/auth/register",
        json={
            "full_name": "Priya Menon",
            "email": "priya@college.edu",
            "password": "Password123",
            "college_name": "IIIT Hyderabad",
            "degree": "B.Tech",
            "department": "Computer Science",
            "current_year": 3,
            "graduation_year": 2027,
        },
    )
    assert reg_res.status_code == 201
    token = reg_res.get_json()["token"]
    headers = {"Authorization": f"Bearer {token}"}

    # Duplicate email prevented
    dup_res = client.post(
        "/api/auth/register",
        json={
            "full_name": "Priya Menon",
            "email": "priya@college.edu",
            "password": "Password123",
            "college_name": "IIIT Hyderabad",
            "degree": "B.Tech",
            "department": "Computer Science",
            "current_year": 3,
            "graduation_year": 2027,
        },
    )
    assert dup_res.status_code == 409

    # 2. Student cannot access admin endpoint
    forbidden = client.get("/api/admin/analytics", headers=headers)
    assert forbidden.status_code == 403

    # 3. Save draft assessment
    draft_res = client.post(
        "/api/assessment",
        headers=headers,
        json={
            "is_draft": True,
            "current_step": 2,
            "degree": "B.Tech",
            "department": "Computer Science",
            "current_year": 3,
            "graduation_year": 2027,
            "cgpa": 8.4,
            "academic_performance": "First Class",
            "skills": [{"name": "Python", "category": "Programming", "proficiency": 4}],
        },
    )
    assert draft_res.status_code == 200
    assert draft_res.get_json()["assessment"]["status"] == "draft"

    # 4. Submit complete assessment with custom skill
    payload = {
        "is_draft": False,
        "degree": "B.Tech",
        "department": "Computer Science",
        "current_year": 3,
        "graduation_year": 2027,
        "cgpa": 8.7,
        "academic_performance": "First Class with Distinction",
        "skills": [
            {"name": "Python", "category": "Programming", "proficiency": 5},
            {"name": "SQL", "category": "Data Analytics", "proficiency": 4},
            {"name": "Excel", "category": "Data Analytics", "proficiency": 4},
            {"name": "Pandas", "category": "Data Analytics", "proficiency": 4},
            {"name": "FastAPI", "category": "Web Development", "proficiency": 3, "is_custom": True},
        ],
        "projects": [
            {
                "title": "Retail Sales Forecasting Dashboard",
                "description": "Forecasted weekly sales using Python and Pandas",
                "technologies": ["Python", "Pandas", "SQL"],
                "complexity": "Intermediate",
                "completion_status": "Completed",
                "github_url": "https://github.com/priya/sales-forecast",
            }
        ],
        "internships": [
            {
                "has_experience": True,
                "company_name": "DataWave",
                "duration_months": 2,
                "domain": "Data Analytics",
            }
        ],
        "certifications": [
            {"title": "Google Data Analytics", "issuing_organisation": "Google", "year_obtained": 2026}
        ],
        "soft_skills": [
            {"name": "Communication", "rating": 4},
            {"name": "Problem-solving", "rating": 5},
            {"name": "Critical thinking", "rating": 4},
            {"name": "Teamwork", "rating": 4},
            {"name": "Leadership", "rating": 4},
            {"name": "Adaptability", "rating": 4},
            {"name": "Time management", "rating": 4},
        ],
        "career_interests": ["Data Analyst", "Data Scientist"],
    }
    submit_res = client.post("/api/assessment", headers=headers, json=payload)
    assert submit_res.status_code == 201
    body = submit_res.get_json()
    assert 0 < body["readiness"]["overall_score"] <= 100
    assert len(body["predictions"]) == 5
    top_pred = body["predictions"][0]
    assert top_pred["role_title"] in ["Data Analyst", "Data Scientist", "Python Developer"]
    assert top_pred["match_percentage"] != top_pred["prediction_confidence"]

    # 5. Reproducibility check via /api/predict
    pred1 = client.post("/api/predict", headers=headers, json={}).get_json()["predictions"]
    pred2 = client.post("/api/predict", headers=headers, json={}).get_json()["predictions"]
    assert pred1 == pred2

    # 6. Skill Gap API
    gap_res = client.get("/api/skill-gap?role=Data+Analyst", headers=headers)
    assert gap_res.status_code == 200
    gap_data = gap_res.get_json()
    assert "Python" in gap_data["existing_skills"]
    assert "Power BI" in gap_data["missing_skills"]

    # 7. Roadmap progress & goal update
    rm_res = client.get("/api/roadmap", headers=headers)
    assert rm_res.status_code == 200
    roadmap = rm_res.get_json()["roadmaps"][0]
    first_task = roadmap["tasks"][0]
    prog_res = client.put(
        "/api/roadmap/progress",
        headers=headers,
        json={"task_id": first_task["id"], "is_completed": True},
    )
    assert prog_res.status_code == 200
    assert prog_res.get_json()["roadmap"]["completion_percentage"] > 0

    # 8. Dashboard & History & Careers
    assert client.get("/api/dashboard/overview", headers=headers).status_code == 200
    assert len(client.get("/api/assessment/history", headers=headers).get_json()["history"]) == 1
    assert len(client.get("/api/careers", headers=headers).get_json()["careers"]) == 12

    # 9. Logout revokes token
    assert client.post("/api/auth/logout", headers=headers).status_code == 200
    assert client.get("/api/student/profile", headers=headers).status_code == 401

    # 10. Admin login & analytics
    admin_login = client.post(
        "/api/auth/login",
        json={"email": "admin@test.edu", "password": "Admin@123"},
    )
    assert admin_login.status_code == 200
    admin_token = admin_login.get_json()["token"]
    admin_res = client.get(
        "/api/admin/analytics",
        headers={"Authorization": f"Bearer {admin_token}"},
    )
    assert admin_res.status_code == 200
    assert admin_res.get_json()["summary"]["total_students"] == 1
    assert admin_res.get_json()["summary"]["total_assessments_completed"] == 1
