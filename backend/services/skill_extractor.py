SKILL_DB = [

    "python",
    "java",
    "sql",
    "mysql",
    "postgresql",

    "html",
    "css",
    "javascript",

    "react",
    "angular",

    "django",
    "flask",
    "fastapi",

    "spring",
    "hibernate",

    "aws",
    "azure",

    "power bi",
    "tableau",
    "excel",

    "mongodb",
    "git",

    "machine learning",
    "deep learning",

    "tensorflow",
    "pandas",
    "numpy"
]


def extract_skills(text):

    text = text.lower()

    skills = []

    for skill in SKILL_DB:

        if skill in text:
            skills.append(skill)

    return list(set(skills))