# AI Career Readiness Analyser

A full-stack AI-powered career readiness evaluation, job-role prediction, skill-gap analysis, and personalized learning roadmap platform built for college students and campus career administrators.

---

## Key Features

1. **Authentication & Role-Based Access Control**
   - Student registration (full academic profile), JWT login/logout with token revocation, forgot-password flow, and student profile management.
   - Protected student routes and admin-only analytics route (`403` enforced on backend & guarded on frontend).

2. **6-Step Student Career Assessment**
   - **Step 1 – Academic Profile**: Degree, department, current year, graduation year, CGPA, performance tier.
   - **Step 2 – Technical Skills**: Proficiency ratings (1–5) across Programming, Web Development, Database, Data Analytics, AI/ML, Cloud & DevOps, plus custom skills.
   - **Step 3 – Projects**: Complexity, completion status, tech stack, GitHub & live demo links.
   - **Step 4 – Internships & Certifications**: Experience duration, domain, role, issuing organizations.
   - **Step 5 – Soft Skills**: 1–5 ratings across 7 core workplace skills.
   - **Step 6 – Career Interests**: Multi-select target career paths + persistent draft saving (`Save Progress`).

3. **Machine Learning Career Prediction Engine (Scikit-learn + Joblib)**
   - Trained on a structured synthetic dataset of **3,840 student profiles** across **12 technology career roles** (`CalibratedClassifierCV` + `RandomForestClassifier`, 5-fold stratified CV).
   - Held-out test metrics: **94.01% Accuracy**, **94.03% Macro F1**, **99.61% Top-3 Accuracy**, **100% Top-5 Accuracy**, **0.1989 Log Loss**.
   - Clearly separates **Calibrated Model Confidence (%)** (`predict_proba`) from **Explainable Role-Match Score (%)** (skill-weighted competency rubric), returning Top-5 roles with existing/missing skills and transparent explanations.

4. **Dynamic Career Readiness Score (0–100)**
   - Weighted pillars: **Technical Skills (35%)**, **Academic Performance (15%)**, **Projects (15%)**, **Internships (10%)**, **Certifications (10%)**, **Soft Skills (15%)**.
   - Categorized into `Beginner`, `Developing`, `Intermediate`, `Career Ready`, and `Highly Prepared`.

5. **Interactive Skill Gap Analysis & 5-Phase Learning Roadmaps**
   - Compares student proficiencies against target role benchmarks with `High`, `Medium`, and `Low` priorities, study duration estimates, and free learning resources.
   - Generates separate 5-phase roadmaps (*Foundation → Intermediate Skills → Advanced Skills → Practical Projects → Interview Preparation*) with task completion tracking and weekly goal updates.

6. **Dashboards, Career Explorer, History & Admin Console**
   - Interactive Recharts visualizations (Readiness Gauge, Technical Skills Radar, Role Comparison Bar, Skill Gap Breakdown, Phase Progress, Readiness Timeline).
   - Searchable 12-role Career Explorer with live student compatibility.
   - Admin Analytics Dashboard with cohort readiness distribution, top recommended roles, common skill gaps, and student activity overview.

---

## Project Structure

```
ai-career-readiness-analyser/
├── .env.example
├── README.md
├── backend/
│   ├── .env.example
│   ├── requirements.txt
│   ├── run.py
│   ├── init_db.py
│   ├── app/
│   │   ├── __init__.py
│   │   ├── config.py
│   │   ├── extensions.py
│   │   ├── models.py               # 15 SQLAlchemy relational tables
│   │   ├── blueprints/             # Modular Flask REST blueprints
│   │   ├── ml/
│   │   │   ├── catalog.py          # Canonical skills, 12 roles, resources
│   │   │   ├── train_model.py      # Synthetic dataset + Scikit-learn trainer
│   │   │   ├── predictor.py        # Joblib model loader & inference engine
│   │   │   └── artifacts/          # career_model.joblib & model_metadata.json
│   │   └── utils/
│   │       ├── auth_utils.py       # PBKDF2 hashing, JWT, RBAC decorators
│   │       ├── scoring.py          # Readiness score, skill-gap & roadmap engines
│   │       └── validators.py
│   └── tests/
│       └── test_api.py
└── frontend/
    ├── .env.example
    ├── package.json
    ├── vite.config.ts
    └── src/
        ├── types/
        ├── services/api.ts
        ├── context/AuthContext.tsx
        ├── components/
        │   ├── charts/
        │   ├── layout/
        │   └── ui/
        └── pages/
```

---

## Setup & Execution

### 1. Backend Setup

```bash
cd backend
python3 -m venv --system-site-packages venv
source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env

# Train & evaluate ML model (generates backend/app/ml/artifacts/career_model.joblib)
python -m app.ml.train_model

# Initialize SQLite database & seed realistic sample data
python init_db.py

# Start Flask API server (port 5001)
python run.py
```

### 2. Frontend Setup

```bash
cd frontend
npm install
cp .env.example .env
npm run dev
```

Open `http://localhost:5173` in your browser.

### 3. Running Backend Tests

```bash
cd backend
PYTHONPATH=. venv/bin/pytest -v tests/test_api.py
```

---

## Demo Accounts (Seeded by `init_db.py`)

| Role | Email | Password |
| :--- | :--- | :--- |
| **Student (Data Track)** | `ananya.sharma@college.edu` | `Student@123` |
| **Student (Full Stack Track)** | `rohan.verma@college.edu` | `Student@123` |
| **Student (AI/ML Developing)** | `meera.nair@college.edu` | `Student@123` |
| **Admin** | `admin@careeranalyser.ai` | `Admin@123` |
