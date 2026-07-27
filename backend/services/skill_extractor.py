import re

# ==========================================
# Comprehensive Skill Database
# ==========================================

SKILL_DB = [

    # Programming Languages
    "python",
    "java",
    "c",
    "c++",
    "c#",
    "javascript",
    "typescript",
    "go",
    "rust",
    "kotlin",
    "swift",
    "php",
    "r",

    # Web Development
    "html",
    "css",
    "bootstrap",
    "tailwind css",

    # Frontend
    "react",
    "next.js",
    "angular",
    "vue",
    "redux",
    "vite",

    # Backend
    "django",
    "flask",
    "fastapi",
    "node.js",
    "express",
    "spring",
    "spring boot",
    "hibernate",

    # Databases
    "sql",
    "mysql",
    "postgresql",
    "mongodb",
    "sqlite",
    "oracle",
    "redis",
    "firebase",

    # Cloud
    "aws",
    "azure",
    "gcp",
    "docker",
    "kubernetes",

    # DevOps
    "git",
    "github",
    "gitlab",
    "jenkins",
    "terraform",
    "ansible",

    # Data Science
    "numpy",
    "pandas",
    "matplotlib",
    "seaborn",
    "scikit-learn",

    # AI / ML
    "machine learning",
    "deep learning",
    "tensorflow",
    "keras",
    "opencv",
    "nlp",
    "llm",
    "generative ai",
    "langchain",

    # APIs
    "rest api",
    "graphql",

    # BI
    "power bi",
    "tableau",
    "excel",

    # Mobile
    "android",
    "flutter",
    "react native",

    # Testing
    "selenium",
    "pytest",
    "junit",

    # Tools
    "linux",
    "postman",
    "figma",
    "jira",

    # Microsoft
    "power apps",
    "power automate",
    "sharepoint",

    # Data Engineering
    "spark",
    "hadoop",
    "airflow",

    # Messaging
    "kafka",
    "rabbitmq"
]

# ==========================================
# Synonyms
# ==========================================

ALIASES = {

    "nodejs": "node.js",

    "node js": "node.js",

    "postgres": "postgresql",

    "postgres sql": "postgresql",

    "ml": "machine learning",

    "ai": "machine learning",

    "js": "javascript",

    "ts": "typescript",

    "springboot": "spring boot",

    "powerapp": "power apps",

    "power automate flow": "power automate"

}

# ==========================================
# Skill Extraction
# ==========================================

def extract_skills(text):

    text = text.lower()

    found = set()

    # Exact skill matching
    for skill in SKILL_DB:

        pattern = r'\b' + re.escape(skill) + r'\b'

        if re.search(pattern, text):

            found.add(skill)

    # Alias matching
    for alias, original in ALIASES.items():

        pattern = r'\b' + re.escape(alias) + r'\b'

        if re.search(pattern, text):

            found.add(original)

    return sorted(list(found))