import os
from datetime import timedelta
from dotenv import load_dotenv

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
load_dotenv(os.path.join(BASE_DIR, ".env"))


class Config:
    SECRET_KEY = os.environ.get("SECRET_KEY", "dev-career-readiness-secret-key-change-me")
    JWT_SECRET_KEY = os.environ.get("JWT_SECRET_KEY", "dev-career-readiness-jwt-secret-change-me")
    JWT_EXPIRATION_HOURS = int(os.environ.get("JWT_EXPIRATION_HOURS", 24))
    JWT_ACCESS_TOKEN_EXPIRES = timedelta(hours=JWT_EXPIRATION_HOURS)

    default_sqlite_path = (
        "/tmp/career_readiness.db"
        if os.environ.get("VERCEL")
        else os.path.join(BASE_DIR, "career_readiness.db")
    )
    db_url = os.environ.get("DATABASE_URL", f"sqlite:///{default_sqlite_path}")
    if db_url.startswith("postgres://"):
        db_url = db_url.replace("postgres://", "postgresql://", 1)
    if db_url.startswith("sqlite:///") and not os.path.isabs(db_url.replace("sqlite:///", "")):
        rel_path = db_url.replace("sqlite:///", "")
        db_url = f"sqlite:///{os.path.join(BASE_DIR, rel_path)}"

    SQLALCHEMY_DATABASE_URI = db_url
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    CORS_ORIGINS = [
        origin.strip()
        for origin in os.environ.get(
            "CORS_ORIGINS", "http://localhost:5173,http://127.0.0.1:5173"
        ).split(",")
        if origin.strip()
    ]

    MODEL_ARTIFACT_DIR = os.path.join(os.path.dirname(__file__), "ml", "artifacts")
    MODEL_PATH = os.path.join(MODEL_ARTIFACT_DIR, "career_model.joblib")
    MODEL_METADATA_PATH = os.path.join(MODEL_ARTIFACT_DIR, "model_metadata.json")
