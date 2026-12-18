"""Canonical catalog of skills, soft skills, 12 career roles, and curated free learning resources."""

SKILL_CATEGORIES = {
    "Programming": ["Python", "Java", "C", "C++", "JavaScript", "TypeScript"],
    "Web Development": ["HTML", "CSS", "React", "Node.js", "Flask", "REST APIs", "Spring Boot"],
    "Database": ["MySQL", "PostgreSQL", "MongoDB", "SQLite", "Data Modeling"],
    "Data Analytics": ["Excel", "SQL", "Power BI", "Tableau", "Pandas", "Statistics", "Data Storytelling"],
    "AI/ML": ["Machine Learning", "Deep Learning", "NLP", "Scikit-learn", "TensorFlow / PyTorch", "MLOps"],
    "Cloud & DevOps": ["AWS", "Azure", "Docker", "Git", "GitHub", "Kubernetes", "Linux", "CI/CD"],
    "Engineering & Security": ["Apache Spark", "ETL Pipelines", "Network Security", "Penetration Testing", "SIEM", "System Design", "Agile & Scrum"],
}

# Skills shown in Step 2 assessment UI by default (matches prompt categories + high-value extras)
DEFAULT_ASSESSMENT_SKILLS = [
    ("Python", "Programming"),
    ("Java", "Programming"),
    ("C", "Programming"),
    ("C++", "Programming"),
    ("JavaScript", "Programming"),
    ("TypeScript", "Programming"),
    ("HTML", "Web Development"),
    ("CSS", "Web Development"),
    ("React", "Web Development"),
    ("Node.js", "Web Development"),
    ("Flask", "Web Development"),
    ("REST APIs", "Web Development"),
    ("Spring Boot", "Web Development"),
    ("MySQL", "Database"),
    ("PostgreSQL", "Database"),
    ("MongoDB", "Database"),
    ("SQLite", "Database"),
    ("Data Modeling", "Database"),
    ("Excel", "Data Analytics"),
    ("SQL", "Data Analytics"),
    ("Power BI", "Data Analytics"),
    ("Tableau", "Data Analytics"),
    ("Pandas", "Data Analytics"),
    ("Statistics", "Data Analytics"),
    ("Data Storytelling", "Data Analytics"),
    ("Machine Learning", "AI/ML"),
    ("Deep Learning", "AI/ML"),
    ("NLP", "AI/ML"),
    ("Scikit-learn", "AI/ML"),
    ("TensorFlow / PyTorch", "AI/ML"),
    ("MLOps", "AI/ML"),
    ("AWS", "Cloud & DevOps"),
    ("Azure", "Cloud & DevOps"),
    ("Docker", "Cloud & DevOps"),
    ("Git", "Cloud & DevOps"),
    ("GitHub", "Cloud & DevOps"),
    ("Kubernetes", "Cloud & DevOps"),
    ("Linux", "Cloud & DevOps"),
    ("CI/CD", "Cloud & DevOps"),
    ("Apache Spark", "Engineering & Security"),
    ("ETL Pipelines", "Engineering & Security"),
    ("Network Security", "Engineering & Security"),
    ("Penetration Testing", "Engineering & Security"),
    ("SIEM", "Engineering & Security"),
    ("System Design", "Engineering & Security"),
    ("Agile & Scrum", "Engineering & Security"),
]

CANONICAL_SKILL_NAMES = [name for name, _ in DEFAULT_ASSESSMENT_SKILLS]

SOFT_SKILLS_LIST = [
    "Communication",
    "Problem-solving",
    "Critical thinking",
    "Teamwork",
    "Leadership",
    "Adaptability",
    "Time management",
]

SKILL_RESOURCES = {
    "Python": {
        "duration": "3 weeks",
        "resources": [
            {"title": "Python Official Tutorial", "url": "https://docs.python.org/3/tutorial/", "provider": "Python.org"},
            {"title": "CS50's Introduction to Programming with Python", "url": "https://cs50.harvard.edu/python/", "provider": "Harvard CS50"},
        ],
    },
    "Java": {
        "duration": "4 weeks",
        "resources": [
            {"title": "Java Programming MOOC", "url": "https://java-programming.mooc.fi/", "provider": "University of Helsinki"},
            {"title": "Dev.java Learning Paths", "url": "https://dev.java/learn/", "provider": "Oracle"},
        ],
    },
    "C": {
        "duration": "3 weeks",
        "resources": [
            {"title": "CS50 C Fundamentals", "url": "https://cs50.harvard.edu/x/", "provider": "Harvard"},
            {"title": "Learn-C.org Interactive", "url": "https://www.learn-c.org/", "provider": "Learn-C"},
        ],
    },
    "C++": {
        "duration": "4 weeks",
        "resources": [
            {"title": "LearnCpp.com Modern C++", "url": "https://www.learncpp.com/", "provider": "LearnCpp"},
            {"title": "CPPReference Guides", "url": "https://en.cppreference.com/", "provider": "CPPReference"},
        ],
    },
    "JavaScript": {
        "duration": "3 weeks",
        "resources": [
            {"title": "The Modern JavaScript Tutorial", "url": "https://javascript.info/", "provider": "JavaScript.info"},
            {"title": "MDN JavaScript Guide", "url": "https://developer.mozilla.org/en-US/docs/Web/JavaScript/Guide", "provider": "MDN Web Docs"},
        ],
    },
    "TypeScript": {
        "duration": "2 weeks",
        "resources": [
            {"title": "TypeScript Handbook", "url": "https://www.typescriptlang.org/docs/handbook/", "provider": "Microsoft"},
            {"title": "Total TypeScript Beginners", "url": "https://www.totaltypescript.com/tutorials/beginners-typescript", "provider": "Total TypeScript"},
        ],
    },
    "HTML": {
        "duration": "1 week",
        "resources": [
            {"title": "MDN Learn HTML", "url": "https://developer.mozilla.org/en-US/docs/Learn/HTML", "provider": "MDN Web Docs"},
        ],
    },
    "CSS": {
        "duration": "2 weeks",
        "resources": [
            {"title": "web.dev Learn CSS", "url": "https://web.dev/learn/css/", "provider": "Google web.dev"},
            {"title": "Flexbox & Grid Interactive Guides", "url": "https://css-tricks.com/snippets/css/a-guide-to-flexbox/", "provider": "CSS-Tricks"},
        ],
    },
    "React": {
        "duration": "3 weeks",
        "resources": [
            {"title": "React Official Documentation", "url": "https://react.dev/learn", "provider": "Meta / React.dev"},
            {"title": "Full Stack Open - React", "url": "https://fullstackopen.com/en/part1", "provider": "University of Helsinki"},
        ],
    },
    "Node.js": {
        "duration": "3 weeks",
        "resources": [
            {"title": "Node.js Learn Guides", "url": "https://nodejs.org/en/learn/getting-started/introduction-to-nodejs", "provider": "OpenJS"},
            {"title": "Full Stack Open - Node & Express", "url": "https://fullstackopen.com/en/part3", "provider": "University of Helsinki"},
        ],
    },
    "Flask": {
        "duration": "2 weeks",
        "resources": [
            {"title": "Flask Official Mega Tutorial & Docs", "url": "https://flask.palletsprojects.com/en/stable/tutorial/", "provider": "Pallets"},
            {"title": "Miguel Grinberg Flask Mega-Tutorial", "url": "https://blog.miguelgrinberg.com/post/the-flask-mega-tutorial-part-i-hello-world", "provider": "Grinberg"},
        ],
    },
    "REST APIs": {
        "duration": "2 weeks",
        "resources": [
            {"title": "RESTful API Design Best Practices", "url": "https://restfulapi.net/", "provider": "RESTfulAPI.net"},
            {"title": "Postman API Fundamentals", "url": "https://academy.postman.com/", "provider": "Postman Academy"},
        ],
    },
    "Spring Boot": {
        "duration": "4 weeks",
        "resources": [
            {"title": "Spring Academy Official Courses", "url": "https://spring.academy/courses", "provider": "VMware / Spring"},
            {"title": "Spring Boot Guides", "url": "https://spring.io/guides", "provider": "Spring.io"},
        ],
    },
    "MySQL": {
        "duration": "2 weeks",
        "resources": [
            {"title": "MySQL Tutorial", "url": "https://dev.mysql.com/doc/mysql-getting-started/en/", "provider": "Oracle MySQL"},
        ],
    },
    "PostgreSQL": {
        "duration": "2 weeks",
        "resources": [
            {"title": "PostgreSQL Tutorial & Exercises", "url": "https://pgexercises.com/", "provider": "PGExercises"},
            {"title": "PostgreSQL Official Docs", "url": "https://www.postgresql.org/docs/current/tutorial.html", "provider": "PostgreSQL"},
        ],
    },
    "MongoDB": {
        "duration": "2 weeks",
        "resources": [
            {"title": "MongoDB University Free Courses", "url": "https://learn.mongodb.com/", "provider": "MongoDB University"},
        ],
    },
    "SQLite": {
        "duration": "1 week",
        "resources": [
            {"title": "SQLite Official Documentation", "url": "https://www.sqlite.org/docs.html", "provider": "SQLite.org"},
        ],
    },
    "Data Modeling": {
        "duration": "2 weeks",
        "resources": [
            {"title": "Dimensional Modeling Fundamentals", "url": "https://www.kimballgroup.com/data-warehouse-business-intelligence-resources/kimball-techniques/dimensional-modeling-techniques/", "provider": "Kimball Group"},
        ],
    },
    "Excel": {
        "duration": "2 weeks",
        "resources": [
            {"title": "Excel Data Analysis Essentials", "url": "https://support.microsoft.com/en-us/excel", "provider": "Microsoft Support"},
            {"title": "ExcelIsFun Pivot & PowerQuery", "url": "https://www.youtube.com/@excelisfun", "provider": "ExcelIsFun"},
        ],
    },
    "SQL": {
        "duration": "3 weeks",
        "resources": [
            {"title": "SQLBolt Interactive Lessons", "url": "https://sqlbolt.com/", "provider": "SQLBolt"},
            {"title": "Mode SQL Analytics Tutorial", "url": "https://mode.com/sql-tutorial/", "provider": "Mode Analytics"},
        ],
    },
    "Power BI": {
        "duration": "2 weeks",
        "resources": [
            {"title": "Microsoft Learn Power BI Path", "url": "https://learn.microsoft.com/en-us/training/powerplatform/power-bi", "provider": "Microsoft Learn"},
            {"title": "Guy in a Cube Power BI", "url": "https://guyinacube.com/", "provider": "Guy in a Cube"},
        ],
    },
    "Tableau": {
        "duration": "2 weeks",
        "resources": [
            {"title": "Tableau Free Training Videos", "url": "https://www.tableau.com/learn/training", "provider": "Salesforce Tableau"},
            {"title": "Tableau Public Gallery & Viz Challenges", "url": "https://public.tableau.com/", "provider": "Tableau Public"},
        ],
    },
    "Pandas": {
        "duration": "2 weeks",
        "resources": [
            {"title": "Kaggle Pandas Micro-Course", "url": "https://www.kaggle.com/learn/pandas", "provider": "Kaggle Learn"},
            {"title": "Pandas 10 Minutes & User Guide", "url": "https://pandas.pydata.org/docs/user_guide/10min.html", "provider": "PyData"},
        ],
    },
    "Statistics": {
        "duration": "3 weeks",
        "resources": [
            {"title": "Khan Academy Statistics & Probability", "url": "https://www.khanacademy.org/math/statistics-probability", "provider": "Khan Academy"},
            {"title": "StatQuest with Josh Starmer", "url": "https://statquest.org/", "provider": "StatQuest"},
        ],
    },
    "Data Storytelling": {
        "duration": "1.5 weeks",
        "resources": [
            {"title": "Storytelling with Data Guide", "url": "https://www.storytellingwithdata.com/blog", "provider": "SWD"},
            {"title": "Google Data Analytics Visualization Principles", "url": "https://www.kaggle.com/learn/data-visualization", "provider": "Kaggle Learn"},
        ],
    },
    "Machine Learning": {
        "duration": "4 weeks",
        "resources": [
            {"title": "Kaggle Intro & Intermediate ML", "url": "https://www.kaggle.com/learn/intro-to-machine-learning", "provider": "Kaggle Learn"},
            {"title": "Stanford CS229 / Machine Learning Notes", "url": "https://cs229.stanford.edu/", "provider": "Stanford"},
        ],
    },
    "Deep Learning": {
        "duration": "4 weeks",
        "resources": [
            {"title": "Practical Deep Learning for Coders", "url": "https://course.fast.ai/", "provider": "fast.ai"},
            {"title": "MIT 6.S191 Introduction to Deep Learning", "url": "https://introtodeeplearning.com/", "provider": "MIT"},
        ],
    },
    "NLP": {
        "duration": "3 weeks",
        "resources": [
            {"title": "Hugging Face NLP Course", "url": "https://huggingface.co/learn/nlp-course/", "provider": "Hugging Face"},
            {"title": "Stanford CS224N NLP Lectures", "url": "https://web.stanford.edu/class/cs224n/", "provider": "Stanford"},
        ],
    },
    "Scikit-learn": {
        "duration": "2 weeks",
        "resources": [
            {"title": "Scikit-learn Official User Guide", "url": "https://scikit-learn.org/stable/user_guide.html", "provider": "Scikit-learn"},
            {"title": "Inria Scikit-learn MOOC", "url": "https://inria.github.io/scikit-learn-mooc/", "provider": "FUN / Inria"},
        ],
    },
    "TensorFlow / PyTorch": {
        "duration": "3 weeks",
        "resources": [
            {"title": "PyTorch Official Tutorials", "url": "https://pytorch.org/tutorials/", "provider": "PyTorch"},
            {"title": "TensorFlow Keras Guides", "url": "https://www.tensorflow.org/tutorials", "provider": "Google TensorFlow"},
        ],
    },
    "MLOps": {
        "duration": "3 weeks",
        "resources": [
            {"title": "Made With ML - MLOps Course", "url": "https://madewithml.com/", "provider": "Made With ML"},
            {"title": "Google ML Engineering Guides", "url": "https://developers.google.com/machine-learning/guides/rules-of-ml", "provider": "Google"},
        ],
    },
    "AWS": {
        "duration": "3 weeks",
        "resources": [
            {"title": "AWS Skill Builder Free Tier", "url": "https://explore.skillbuilder.aws/learn", "provider": "Amazon AWS"},
            {"title": "AWS Cloud Practitioner Essentials", "url": "https://aws.amazon.com/training/digital/aws-cloud-practitioner-essentials/", "provider": "AWS Training"},
        ],
    },
    "Azure": {
        "duration": "3 weeks",
        "resources": [
            {"title": "Microsoft Learn Azure Fundamentals", "url": "https://learn.microsoft.com/en-us/training/azure/", "provider": "Microsoft Learn"},
        ],
    },
    "Docker": {
        "duration": "2 weeks",
        "resources": [
            {"title": "Docker Official Getting Started", "url": "https://docs.docker.com/get-started/", "provider": "Docker"},
            {"title": "DevOps with Docker MOOC", "url": "https://devopswithdocker.com/", "provider": "University of Helsinki"},
        ],
    },
    "Git": {
        "duration": "1 week",
        "resources": [
            {"title": "Pro Git Book (Free)", "url": "https://git-scm.com/book/en/v2", "provider": "Git-SCM"},
            {"title": "Learn Git Branching", "url": "https://learngitbranching.js.org/", "provider": "Interactive"},
        ],
    },
    "GitHub": {
        "duration": "1 week",
        "resources": [
            {"title": "GitHub Skills Interactive Courses", "url": "https://skills.github.com/", "provider": "GitHub"},
        ],
    },
    "Kubernetes": {
        "duration": "3 weeks",
        "resources": [
            {"title": "Kubernetes Basics Interactive Tutorial", "url": "https://kubernetes.io/docs/tutorials/kubernetes-basics/", "provider": "CNCF"},
        ],
    },
    "Linux": {
        "duration": "2 weeks",
        "resources": [
            {"title": "Linux Journey", "url": "https://linuxjourney.com/", "provider": "Linux Journey"},
            {"title": "The Missing Semester of Your CS Education", "url": "https://missing.csail.mit.edu/", "provider": "MIT CSAIL"},
        ],
    },
    "CI/CD": {
        "duration": "2 weeks",
        "resources": [
            {"title": "GitHub Actions Documentation & Labs", "url": "https://docs.github.com/en/actions", "provider": "GitHub"},
        ],
    },
    "Apache Spark": {
        "duration": "3 weeks",
        "resources": [
            {"title": "PySpark Official Quickstart", "url": "https://spark.apache.org/docs/latest/api/python/getting_started/index.html", "provider": "Apache Spark"},
        ],
    },
    "ETL Pipelines": {
        "duration": "3 weeks",
        "resources": [
            {"title": "Data Engineering Zoomcamp", "url": "https://github.com/DataTalksClub/data-engineering-zoomcamp", "provider": "DataTalksClub"},
        ],
    },
    "Network Security": {
        "duration": "3 weeks",
        "resources": [
            {"title": "TryHackMe Pre-Security & SOC Paths", "url": "https://tryhackme.com/", "provider": "TryHackMe"},
            {"title": "Professor Messer Network+ / Security+", "url": "https://www.professormesser.com/", "provider": "Professor Messer"},
        ],
    },
    "Penetration Testing": {
        "duration": "4 weeks",
        "resources": [
            {"title": "PortSwigger Web Security Academy", "url": "https://portswigger.net/web-security", "provider": "PortSwigger"},
            {"title": "OWASP Testing Guide", "url": "https://owasp.org/www-project-web-security-testing-guide/", "provider": "OWASP"},
        ],
    },
    "SIEM": {
        "duration": "2 weeks",
        "resources": [
            {"title": "Elastic SIEM & Security Labs", "url": "https://www.elastic.co/training/free", "provider": "Elastic"},
            {"title": "Blue Team Labs Online Free Labs", "url": "https://blueteamlabs.online/", "provider": "BTLO"},
        ],
    },
    "System Design": {
        "duration": "3 weeks",
        "resources": [
            {"title": "System Design Primer", "url": "https://github.com/donnemartin/system-design-primer", "provider": "GitHub Open Source"},
        ],
    },
    "Agile & Scrum": {
        "duration": "1 week",
        "resources": [
            {"title": "Scrum Guide Official", "url": "https://scrumguides.org/scrum-guide.html", "provider": "Scrum.org"},
        ],
    },
}


CAREER_ROLES_CATALOG = [
    {
        "slug": "data-analyst",
        "title": "Data Analyst",
        "overview": "Transforms raw operational and business data into actionable insights through SQL querying, statistical exploration, clean dashboards, and executive storytelling.",
        "required_technical_skills": [
            {"name": "Python", "weight": 0.16, "target_proficiency": 4, "priority": "High Priority"},
            {"name": "SQL", "weight": 0.22, "target_proficiency": 4, "priority": "High Priority"},
            {"name": "Excel", "weight": 0.14, "target_proficiency": 4, "priority": "High Priority"},
            {"name": "Pandas", "weight": 0.14, "target_proficiency": 4, "priority": "High Priority"},
            {"name": "Power BI", "weight": 0.12, "target_proficiency": 3, "priority": "High Priority"},
            {"name": "Tableau", "weight": 0.08, "target_proficiency": 3, "priority": "Medium Priority"},
            {"name": "Statistics", "weight": 0.08, "target_proficiency": 3, "priority": "Medium Priority"},
            {"name": "Data Storytelling", "weight": 0.06, "target_proficiency": 3, "priority": "Low Priority"},
        ],
        "required_soft_skills": ["Communication", "Critical thinking", "Problem-solving", "Time management"],
        "common_tools": ["SQL", "Excel", "Power BI", "Tableau", "Pandas", "Jupyter Notebook", "PostgreSQL"],
        "responsibilities": [
            "Write complex SQL queries to extract, clean, and join multi-table datasets",
            "Build automated KPI dashboards in Power BI or Tableau for stakeholders",
            "Perform exploratory data analysis and hypothesis testing to identify business trends",
            "Present clear, data-backed narratives and recommendations to product and leadership teams",
        ],
        "suggested_projects": [
            "E-Commerce Cohort Retention & Revenue Funnel Dashboard (SQL + Power BI)",
            "Customer Churn Exploratory Analysis & Segmentation Notebook (Python + Pandas)",
            "Supply Chain Delivery Delay Root-Cause Case Study (Excel + Tableau)",
        ],
        "interview_topics": [
            "SQL Window Functions (RANK, LAG, CTEs) & Query Optimization",
            "A/B Testing, P-values, and Descriptive vs Inferential Statistics",
            "KPI Definition & Business Case Root-Cause Analysis",
            "Data Cleaning Edge Cases & Dashboard Design Tradeoffs",
        ],
        "avg_entry_salary_range": "$62,000 – $85,000 / ₹5.5 – ₹10 LPA",
        "demand_level": "Very High",
        "internship_keywords": ["data", "analytics", "bi", "analyst", "reporting"],
    },
    {
        "slug": "data-scientist",
        "title": "Data Scientist",
        "overview": "Designs statistical experiments and predictive machine learning models to solve complex forecasting, personalization, and decision-intelligence problems.",
        "required_technical_skills": [
            {"name": "Python", "weight": 0.18, "target_proficiency": 4, "priority": "High Priority"},
            {"name": "Statistics", "weight": 0.16, "target_proficiency": 4, "priority": "High Priority"},
            {"name": "Machine Learning", "weight": 0.18, "target_proficiency": 4, "priority": "High Priority"},
            {"name": "Scikit-learn", "weight": 0.14, "target_proficiency": 4, "priority": "High Priority"},
            {"name": "Pandas", "weight": 0.12, "target_proficiency": 4, "priority": "Medium Priority"},
            {"name": "SQL", "weight": 0.10, "target_proficiency": 3, "priority": "Medium Priority"},
            {"name": "Deep Learning", "weight": 0.06, "target_proficiency": 3, "priority": "Low Priority"},
            {"name": "Data Storytelling", "weight": 0.06, "target_proficiency": 3, "priority": "Low Priority"},
        ],
        "required_soft_skills": ["Critical thinking", "Problem-solving", "Communication", "Adaptability"],
        "common_tools": ["Python", "Scikit-learn", "Pandas", "Jupyter", "SQL", "PyTorch", "MLflow"],
        "responsibilities": [
            "Formulate business problems as supervised, unsupervised, or causal inference tasks",
            "Engineer features, train models, and validate performance using cross-validation and calibration",
            "Design and analyze controlled experiments (A/B tests) and uplift studies",
            "Communicate model assumptions, uncertainty, and ROI to engineering and business partners",
        ],
        "suggested_projects": [
            "Credit Risk Scoring Pipeline with Calibrated Probabilities & SHAP Explainability",
            "Dynamic Demand Forecasting System with Time-Series Cross-Validation",
            "Customer Lifetime Value & Recommendation Engine using Collaborative Filtering",
        ],
        "interview_topics": [
            "Bias-Variance Tradeoff, Regularization, and Gradient Boosting",
            "Probability Distributions, Hypothesis Testing & Bayesian Inference",
            "Precision-Recall vs ROC-AUC & Imbalanced Dataset Strategies",
            "Feature Selection, Data Leakage Prevention & Experimentation",
        ],
        "avg_entry_salary_range": "$85,000 – $120,000 / ₹8 – ₹16 LPA",
        "demand_level": "High",
        "internship_keywords": ["data science", "machine learning", "analytics", "research"],
    },
    {
        "slug": "data-engineer",
        "title": "Data Engineer",
        "overview": "Architects reliable, scalable data pipelines, warehouses, and streaming architectures that power analytics and machine learning across the organization.",
        "required_technical_skills": [
            {"name": "Python", "weight": 0.18, "target_proficiency": 4, "priority": "High Priority"},
            {"name": "SQL", "weight": 0.20, "target_proficiency": 5, "priority": "High Priority"},
            {"name": "ETL Pipelines", "weight": 0.16, "target_proficiency": 4, "priority": "High Priority"},
            {"name": "PostgreSQL", "weight": 0.12, "target_proficiency": 4, "priority": "High Priority"},
            {"name": "Apache Spark", "weight": 0.12, "target_proficiency": 3, "priority": "Medium Priority"},
            {"name": "Data Modeling", "weight": 0.10, "target_proficiency": 4, "priority": "Medium Priority"},
            {"name": "AWS", "weight": 0.06, "target_proficiency": 3, "priority": "Low Priority"},
            {"name": "Docker", "weight": 0.06, "target_proficiency": 3, "priority": "Low Priority"},
        ],
        "required_soft_skills": ["Problem-solving", "Teamwork", "Time management", "Critical thinking"],
        "common_tools": ["Python", "SQL", "Apache Spark", "Airflow", "PostgreSQL", "Docker", "AWS S3/Glue"],
        "responsibilities": [
            "Design fault-tolerant batch and streaming ETL/ELT ingestion pipelines",
            "Model star/snowflake schemas in cloud data warehouses for fast analytical queries",
            "Ensure data quality, lineage, partitioning, and SLA monitoring",
            "Optimize distributed Spark jobs and SQL execution plans",
        ],
        "suggested_projects": [
            "End-to-End Automated ELT Pipeline (API Ingestion -> PostgreSQL Warehouse -> Analytics Marts)",
            "Real-Time Clickstream Log Aggregator with PySpark & Partitioned Parquet Storage",
            "Data Quality Monitoring Framework with Schema Validation Alerts",
        ],
        "interview_topics": [
            "Star Schema vs Snowflake Schema & Slowly Changing Dimensions (SCD Type 2)",
            "Distributed Computing Concepts (Shuffling, Partitioning, Skew in Spark)",
            "Idempotency, Backfilling & Late-Arriving Data in Pipelines",
            "Advanced SQL Indexing, Partitioning & Query Execution Plans",
        ],
        "avg_entry_salary_range": "$85,000 – $118,000 / ₹7.5 – ₹15 LPA",
        "demand_level": "Very High",
        "internship_keywords": ["data engineering", "etl", "pipeline", "database", "backend"],
    },
    {
        "slug": "ai-ml-engineer",
        "title": "AI/ML Engineer",
        "overview": "Builds, optimizes, and deploys production machine learning, deep learning, and NLP systems into scalable low-latency services.",
        "required_technical_skills": [
            {"name": "Python", "weight": 0.18, "target_proficiency": 5, "priority": "High Priority"},
            {"name": "Machine Learning", "weight": 0.18, "target_proficiency": 4, "priority": "High Priority"},
            {"name": "Deep Learning", "weight": 0.14, "target_proficiency": 4, "priority": "High Priority"},
            {"name": "Scikit-learn", "weight": 0.12, "target_proficiency": 4, "priority": "High Priority"},
            {"name": "TensorFlow / PyTorch", "weight": 0.14, "target_proficiency": 4, "priority": "Medium Priority"},
            {"name": "NLP", "weight": 0.10, "target_proficiency": 3, "priority": "Medium Priority"},
            {"name": "Docker", "weight": 0.08, "target_proficiency": 3, "priority": "Medium Priority"},
            {"name": "MLOps", "weight": 0.06, "target_proficiency": 3, "priority": "Low Priority"},
        ],
        "required_soft_skills": ["Problem-solving", "Critical thinking", "Adaptability", "Teamwork"],
        "common_tools": ["Python", "PyTorch", "Scikit-learn", "Docker", "Flask/FastAPI", "Hugging Face", "AWS"],
        "responsibilities": [
            "Train, fine-tune, and evaluate deep neural networks and classical ML pipelines",
            "Containerize inference APIs and optimize model latency, batching, and memory",
            "Implement CI/CD for ML models, experiment tracking, and drift detection",
            "Collaborate with backend teams to integrate AI capabilities safely in production",
        ],
        "suggested_projects": [
            "Semantic Document Search & RAG Question-Answering API with Containerized Inference",
            "Multi-Class Medical/Defect Image Classifier Deployed via Flask + Docker",
            "Automated Model Training & Drift Monitoring Pipeline with Scikit-learn + Joblib",
        ],
        "interview_topics": [
            "Transformers, Attention Mechanisms, Embeddings & Fine-Tuning",
            "Model Serving Latency, Quantization, Batching & API Design",
            "Backpropagation, Optimizers (AdamW), Overfitting & Evaluation Metrics",
            "ML System Design (Feature Stores, Online vs Offline Inference)",
        ],
        "avg_entry_salary_range": "$95,000 – $135,000 / ₹9 – ₹18 LPA",
        "demand_level": "Very High",
        "internship_keywords": ["ai", "ml", "machine learning", "deep learning", "nlp", "computer vision"],
    },
    {
        "slug": "python-developer",
        "title": "Python Developer",
        "overview": "Develops clean, maintainable server-side applications, automation tooling, REST APIs, and data-driven backend services in Python.",
        "required_technical_skills": [
            {"name": "Python", "weight": 0.26, "target_proficiency": 5, "priority": "High Priority"},
            {"name": "Flask", "weight": 0.16, "target_proficiency": 4, "priority": "High Priority"},
            {"name": "REST APIs", "weight": 0.14, "target_proficiency": 4, "priority": "High Priority"},
            {"name": "SQL", "weight": 0.12, "target_proficiency": 4, "priority": "Medium Priority"},
            {"name": "PostgreSQL", "weight": 0.10, "target_proficiency": 3, "priority": "Medium Priority"},
            {"name": "Git", "weight": 0.08, "target_proficiency": 4, "priority": "Medium Priority"},
            {"name": "Docker", "weight": 0.08, "target_proficiency": 3, "priority": "Low Priority"},
            {"name": "Pandas", "weight": 0.06, "target_proficiency": 3, "priority": "Low Priority"},
        ],
        "required_soft_skills": ["Problem-solving", "Communication", "Teamwork", "Time management"],
        "common_tools": ["Python", "Flask", "FastAPI/Django", "PostgreSQL", "SQLite", "Pytest", "Docker", "Git"],
        "responsibilities": [
            "Build modular Python services, CLI automation scripts, and RESTful APIs",
            "Write unit and integration tests using pytest with strong code coverage",
            "Design ORM schemas and optimize database queries for reliability",
            "Maintain clean packaging, virtual environments, and CI pipelines",
        ],
        "suggested_projects": [
            "JWT-Authenticated Task & Analytics REST API with Flask, SQLAlchemy & Pytest",
            "Automated Web Scraper & Price-Alert CLI/Background Worker",
            "Multi-Tenant URL Shortener with Rate Limiting & Analytics",
        ],
        "interview_topics": [
            "Python Internals (GIL, Generators, Decorators, Context Managers, Asyncio)",
            "OOP, SOLID Principles & Design Patterns in Python",
            "SQLAlchemy ORM vs Raw SQL, N+1 Queries & Transactions",
            "Testing Strategies, Mocking & Error Handling",
        ],
        "avg_entry_salary_range": "$72,000 – $102,000 / ₹5 – ₹11 LPA",
        "demand_level": "High",
        "internship_keywords": ["python", "backend", "flask", "django", "automation"],
    },
    {
        "slug": "java-developer",
        "title": "Java Developer",
        "overview": "Engineers robust, high-throughput enterprise backends, microservices, and object-oriented systems using Java and the Spring ecosystem.",
        "required_technical_skills": [
            {"name": "Java", "weight": 0.28, "target_proficiency": 5, "priority": "High Priority"},
            {"name": "Spring Boot", "weight": 0.18, "target_proficiency": 4, "priority": "High Priority"},
            {"name": "REST APIs", "weight": 0.14, "target_proficiency": 4, "priority": "High Priority"},
            {"name": "SQL", "weight": 0.12, "target_proficiency": 4, "priority": "Medium Priority"},
            {"name": "MySQL", "weight": 0.10, "target_proficiency": 3, "priority": "Medium Priority"},
            {"name": "Git", "weight": 0.08, "target_proficiency": 4, "priority": "Medium Priority"},
            {"name": "Docker", "weight": 0.05, "target_proficiency": 3, "priority": "Low Priority"},
            {"name": "System Design", "weight": 0.05, "target_proficiency": 3, "priority": "Low Priority"},
        ],
        "required_soft_skills": ["Problem-solving", "Teamwork", "Time management", "Critical thinking"],
        "common_tools": ["Java 17+", "Spring Boot", "Maven/Gradle", "MySQL/PostgreSQL", "JUnit", "Docker", "Git"],
        "responsibilities": [
            "Develop scalable REST microservices using Spring Boot, Spring Security, and JPA/Hibernate",
            "Implement clean object-oriented domain models and concurrent Java services",
            "Write JUnit/Mockito test suites and enforce static code quality",
            "Tune JVM memory, thread pools, and relational database indexes",
        ],
        "suggested_projects": [
            "Banking Ledger Microservice with Spring Boot, JWT Auth & MySQL Transactions",
            "Hospital Appointment & Billing System with Role-Based Access Control",
            "Distributed Rate-Limiter & Order Processing Service",
        ],
        "interview_topics": [
            "Java Collections, Streams API, Generics & Concurrency (CompletableFuture, Locks)",
            "JVM Architecture, Garbage Collection & Memory Management",
            "Spring Boot Dependency Injection, Hibernate Lifecycle & ACID Transactions",
            "Data Structures, Algorithms & Low-Level Design Patterns",
        ],
        "avg_entry_salary_range": "$75,000 – $105,000 / ₹5.5 – ₹12 LPA",
        "demand_level": "High",
        "internship_keywords": ["java", "spring", "enterprise", "backend", "software"],
    },
    {
        "slug": "full-stack-developer",
        "title": "Full Stack Developer",
        "overview": "Delivers complete end-to-end web products spanning responsive React/TypeScript user interfaces, RESTful backend APIs, databases, and cloud deployment.",
        "required_technical_skills": [
            {"name": "JavaScript", "weight": 0.16, "target_proficiency": 4, "priority": "High Priority"},
            {"name": "React", "weight": 0.16, "target_proficiency": 4, "priority": "High Priority"},
            {"name": "Node.js", "weight": 0.14, "target_proficiency": 4, "priority": "High Priority"},
            {"name": "HTML", "weight": 0.10, "target_proficiency": 4, "priority": "High Priority"},
            {"name": "CSS", "weight": 0.10, "target_proficiency": 4, "priority": "Medium Priority"},
            {"name": "SQL", "weight": 0.10, "target_proficiency": 3, "priority": "Medium Priority"},
            {"name": "MongoDB", "weight": 0.08, "target_proficiency": 3, "priority": "Medium Priority"},
            {"name": "Git", "weight": 0.08, "target_proficiency": 4, "priority": "Low Priority"},
            {"name": "REST APIs", "weight": 0.08, "target_proficiency": 4, "priority": "Low Priority"},
        ],
        "required_soft_skills": ["Problem-solving", "Adaptability", "Communication", "Teamwork"],
        "common_tools": ["React", "TypeScript", "Node.js/Flask", "PostgreSQL/MongoDB", "Tailwind CSS", "Docker", "Git"],
        "responsibilities": [
            "Architect responsive frontend interfaces with state management and smooth UX",
            "Design secure backend APIs with authentication, validation, and database persistence",
            "Integrate frontend and backend seamlessly and handle error states gracefully",
            "Ship features end-to-end with automated tests and containerized deployments",
        ],
        "suggested_projects": [
            "SaaS Project Management & Kanban Platform (React + Node/Flask + PostgreSQL)",
            "Real-Time Collaborative Study Room with Auth, WebSockets & Analytics",
            "Full-Stack Campus Placement Portal with Role-Based Dashboards",
        ],
        "interview_topics": [
            "React Component Lifecycle, Hooks, State & Performance Optimization",
            "REST API Security (JWT, CORS, XSS/CSRF, Input Validation)",
            "Database Schema Design (SQL vs NoSQL Tradeoffs)",
            "End-to-End Request Lifecycle, Caching & Deployment Architecture",
        ],
        "avg_entry_salary_range": "$78,000 – $112,000 / ₹6 – ₹13 LPA",
        "demand_level": "Very High",
        "internship_keywords": ["full stack", "fullstack", "web", "mern", "software"],
    },
    {
        "slug": "frontend-developer",
        "title": "Frontend Developer",
        "overview": "Crafts accessible, high-performance, visually polished web applications with modern React, TypeScript, CSS architecture, and state management.",
        "required_technical_skills": [
            {"name": "JavaScript", "weight": 0.22, "target_proficiency": 5, "priority": "High Priority"},
            {"name": "React", "weight": 0.22, "target_proficiency": 4, "priority": "High Priority"},
            {"name": "HTML", "weight": 0.16, "target_proficiency": 5, "priority": "High Priority"},
            {"name": "CSS", "weight": 0.16, "target_proficiency": 4, "priority": "High Priority"},
            {"name": "TypeScript", "weight": 0.10, "target_proficiency": 4, "priority": "Medium Priority"},
            {"name": "Git", "weight": 0.08, "target_proficiency": 3, "priority": "Medium Priority"},
            {"name": "REST APIs", "weight": 0.06, "target_proficiency": 3, "priority": "Low Priority"},
        ],
        "required_soft_skills": ["Communication", "Teamwork", "Adaptability", "Critical thinking"],
        "common_tools": ["React", "TypeScript", "Tailwind CSS", "Vite", "Chrome DevTools", "Figma", "Git"],
        "responsibilities": [
            "Translate design systems into reusable, accessible, responsive React components",
            "Optimize Core Web Vitals, bundle sizes, rendering performance, and animations",
            "Integrate REST/GraphQL endpoints with resilient loading and error boundaries",
            "Ensure keyboard navigation, WCAG contrast compliance, and cross-browser support",
        ],
        "suggested_projects": [
            "Interactive Financial Analytics Dashboard with Accessible Charts & Responsive Grid",
            "Design System Component Library in React + TypeScript + Tailwind CSS",
            "Multi-Step SaaS Onboarding Flow with Form Validation & Local Draft Sync",
        ],
        "interview_topics": [
            "JavaScript Event Loop, Closures, Promises & DOM Manipulation",
            "React Reconciliation, Custom Hooks, Memoization & Context vs External State",
            "CSS Layout (Grid, Flexbox), Specificity & Responsive Architecture",
            "Web Accessibility (ARIA, Semantics) & Performance Profiling",
        ],
        "avg_entry_salary_range": "$70,000 – $102,000 / ₹5 – ₹11 LPA",
        "demand_level": "High",
        "internship_keywords": ["frontend", "ui", "react", "web design", "javascript"],
    },
    {
        "slug": "backend-developer",
        "title": "Backend Developer",
        "overview": "Builds resilient APIs, authentication systems, data persistence layers, and distributed backend services engineered for scale and security.",
        "required_technical_skills": [
            {"name": "Python", "weight": 0.14, "target_proficiency": 4, "priority": "High Priority"},
            {"name": "Node.js", "weight": 0.14, "target_proficiency": 4, "priority": "High Priority"},
            {"name": "REST APIs", "weight": 0.16, "target_proficiency": 4, "priority": "High Priority"},
            {"name": "SQL", "weight": 0.16, "target_proficiency": 4, "priority": "High Priority"},
            {"name": "PostgreSQL", "weight": 0.12, "target_proficiency": 4, "priority": "Medium Priority"},
            {"name": "Docker", "weight": 0.10, "target_proficiency": 3, "priority": "Medium Priority"},
            {"name": "System Design", "weight": 0.10, "target_proficiency": 3, "priority": "Medium Priority"},
            {"name": "Git", "weight": 0.08, "target_proficiency": 4, "priority": "Low Priority"},
        ],
        "required_soft_skills": ["Problem-solving", "Critical thinking", "Teamwork", "Time management"],
        "common_tools": ["Node.js/Flask/Spring", "PostgreSQL", "Redis", "Docker", "Postman", "Git", "Linux"],
        "responsibilities": [
            "Design clean API contracts, authentication/authorization flows, and rate limiting",
            "Model normalized relational databases and write high-performance queries",
            "Implement background queues, caching layers, and structured observability logs",
            "Ensure fault tolerance, transaction atomicity, and automated integration tests",
        ],
        "suggested_projects": [
            "Multi-Role Event Ticketing API with Concurrency-Safe Seat Locking",
            "Distributed Webhook Delivery Service with Retries & Exponential Backoff",
            "API Gateway & Auth Microservice using JWT, RBAC & Docker Compose",
        ],
        "interview_topics": [
            "ACID Transactions, Isolation Levels, Indexing & Query Optimization",
            "Authentication (JWT vs Sessions, OAuth2, Hashing) & Security Hardening",
            "Caching Strategies, Message Queues & Horizontal Scaling",
            "HTTP Semantics, Idempotency & Clean Error Handling",
        ],
        "avg_entry_salary_range": "$78,000 – $112,000 / ₹6 – ₹13 LPA",
        "demand_level": "Very High",
        "internship_keywords": ["backend", "api", "server", "node", "flask", "microservices"],
    },
    {
        "slug": "cloud-engineer",
        "title": "Cloud Engineer",
        "overview": "Designs, automates, and operates secure cloud infrastructure, container orchestration, and CI/CD delivery pipelines on AWS and Azure.",
        "required_technical_skills": [
            {"name": "AWS", "weight": 0.22, "target_proficiency": 4, "priority": "High Priority"},
            {"name": "Docker", "weight": 0.18, "target_proficiency": 4, "priority": "High Priority"},
            {"name": "Linux", "weight": 0.16, "target_proficiency": 4, "priority": "High Priority"},
            {"name": "CI/CD", "weight": 0.14, "target_proficiency": 4, "priority": "High Priority"},
            {"name": "Kubernetes", "weight": 0.10, "target_proficiency": 3, "priority": "Medium Priority"},
            {"name": "Azure", "weight": 0.08, "target_proficiency": 3, "priority": "Medium Priority"},
            {"name": "Python", "weight": 0.06, "target_proficiency": 3, "priority": "Low Priority"},
            {"name": "Git", "weight": 0.06, "target_proficiency": 4, "priority": "Low Priority"},
        ],
        "required_soft_skills": ["Problem-solving", "Adaptability", "Time management", "Teamwork"],
        "common_tools": ["AWS", "Azure", "Docker", "Kubernetes", "GitHub Actions", "Terraform", "Linux Bash"],
        "responsibilities": [
            "Provision VPC networking, IAM least-privilege policies, and scalable compute clusters",
            "Containerize applications and orchestrate zero-downtime deployments",
            "Automate build, test, security scanning, and release workflows via CI/CD",
            "Monitor cloud costs, latency metrics, alerting, and disaster recovery drills",
        ],
        "suggested_projects": [
            "Containerized Three-Tier Web App Deployed via CI/CD on AWS ECS/EC2",
            "Automated Kubernetes Microservices Cluster with Health Probes & Autoscaling",
            "Serverless Log Ingestion & Cloud Cost Alerting Pipeline",
        ],
        "interview_topics": [
            "Networking Fundamentals (DNS, VPC, Subnets, Load Balancers, TLS)",
            "Containers vs VMs, Multi-Stage Dockerfiles & Kubernetes Pods/Services",
            "IAM Policies, Secrets Management & Cloud High Availability",
            "CI/CD Pipeline Design, Rollbacks & Infrastructure as Code",
        ],
        "avg_entry_salary_range": "$85,000 – $120,000 / ₹7 – ₹14 LPA",
        "demand_level": "Very High",
        "internship_keywords": ["cloud", "devops", "aws", "azure", "infrastructure", "sre"],
    },
    {
        "slug": "cybersecurity-analyst",
        "title": "Cybersecurity Analyst",
        "overview": "Protects organizational networks, endpoints, and applications through threat detection, vulnerability assessment, SIEM monitoring, and incident response.",
        "required_technical_skills": [
            {"name": "Network Security", "weight": 0.22, "target_proficiency": 4, "priority": "High Priority"},
            {"name": "Linux", "weight": 0.16, "target_proficiency": 4, "priority": "High Priority"},
            {"name": "SIEM", "weight": 0.16, "target_proficiency": 4, "priority": "High Priority"},
            {"name": "Penetration Testing", "weight": 0.16, "target_proficiency": 3, "priority": "High Priority"},
            {"name": "Python", "weight": 0.12, "target_proficiency": 3, "priority": "Medium Priority"},
            {"name": "AWS", "weight": 0.10, "target_proficiency": 3, "priority": "Medium Priority"},
            {"name": "SQL", "weight": 0.08, "target_proficiency": 3, "priority": "Low Priority"},
        ],
        "required_soft_skills": ["Critical thinking", "Problem-solving", "Communication", "Adaptability"],
        "common_tools": ["Wireshark", "Nmap", "Burp Suite", "Splunk/Elastic SIEM", "Linux", "OWASP ZAP", "Python"],
        "responsibilities": [
            "Monitor SIEM alerts, triage security incidents, and analyze network packet captures",
            "Conduct vulnerability scans and web application penetration tests (OWASP Top 10)",
            "Write Python/Bash scripts to automate log parsing and threat indicator enrichment",
            "Document remediation steps and harden cloud and Linux configurations",
        ],
        "suggested_projects": [
            "Home SOC Lab with Elastic SIEM Log Ingestion & Brute-Force Detection Rules",
            "Python Automated Port & HTTP Header Security Scanner",
            "OWASP Top 10 Vulnerable App Audit & Remediation Report",
        ],
        "interview_topics": [
            "TCP/IP, DNS, HTTP/HTTPS, Firewalls & Packet Analysis",
            "OWASP Top 10 Vulnerabilities (SQLi, XSS, SSRF, Broken Access Control)",
            "Incident Response Lifecycle & SIEM Alert Triage Scenarios",
            "Symmetric/Asymmetric Cryptography, Hashing & TLS Handshake",
        ],
        "avg_entry_salary_range": "$76,000 – $108,000 / ₹6 – ₹12 LPA",
        "demand_level": "Very High",
        "internship_keywords": ["security", "cyber", "soc", "infosec", "pentest"],
    },
    {
        "slug": "business-analyst",
        "title": "Business Analyst",
        "overview": "Bridges business strategy and technology delivery by eliciting requirements, modeling processes, querying KPIs, and driving stakeholder alignment.",
        "required_technical_skills": [
            {"name": "Excel", "weight": 0.22, "target_proficiency": 4, "priority": "High Priority"},
            {"name": "SQL", "weight": 0.20, "target_proficiency": 4, "priority": "High Priority"},
            {"name": "Power BI", "weight": 0.16, "target_proficiency": 4, "priority": "High Priority"},
            {"name": "Data Storytelling", "weight": 0.14, "target_proficiency": 4, "priority": "High Priority"},
            {"name": "Agile & Scrum", "weight": 0.12, "target_proficiency": 4, "priority": "Medium Priority"},
            {"name": "Tableau", "weight": 0.08, "target_proficiency": 3, "priority": "Medium Priority"},
            {"name": "Python", "weight": 0.08, "target_proficiency": 3, "priority": "Low Priority"},
        ],
        "required_soft_skills": ["Communication", "Leadership", "Critical thinking", "Time management"],
        "common_tools": ["Excel", "SQL", "Power BI", "Tableau", "Jira", "Confluence", "Figma/Miro"],
        "responsibilities": [
            "Gather, structure, and validate business requirements and user stories with stakeholders",
            "Analyze operational metrics using SQL and Excel to quantify product opportunities",
            "Design executive dashboards and process flow diagrams to reduce bottlenecks",
            "Facilitate sprint planning, UAT sign-offs, and cross-functional communication",
        ],
        "suggested_projects": [
            "FinTech Onboarding Conversion Funnel Audit & PRD + Power BI KPI Pack",
            "Retail Inventory & Margin Optimization Model in Excel + SQL",
            "Campus Operations Process Redesign & Agile Backlog Case Study",
        ],
        "interview_topics": [
            "Writing Clear User Stories, Acceptance Criteria & BRD/PRD Documents",
            "SQL Aggregations, Joins & Business Metric Calculations (CAC, LTV, Retention)",
            "Guesstimates, Root-Cause Case Studies & Stakeholder Conflict Resolution",
            "Agile Ceremonies, Prioritization Frameworks (RICE, MoSCoW)",
        ],
        "avg_entry_salary_range": "$65,000 – $92,000 / ₹5 – ₹10 LPA",
        "demand_level": "High",
        "internship_keywords": ["business analyst", "product", "operations", "consulting", "strategy"],
    },
]

ROLE_BY_TITLE = {role["title"]: role for role in CAREER_ROLES_CATALOG}
ROLE_TITLES = [role["title"] for role in CAREER_ROLES_CATALOG]
