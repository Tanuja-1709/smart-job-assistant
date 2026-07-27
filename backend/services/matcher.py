import re


# ==========================
# Calculate AI Match Score
# ==========================

def calculate_match(
    user_skills,
    job_skills,
    user_profile,
    job_profile
):

    # --------------------------
    # Normalize Skills
    # --------------------------

    user_skills = [
        skill.lower().strip()
        for skill in user_skills
    ]

    job_skills = [
        skill.lower().strip()
        for skill in job_skills
    ]

    matched_skills = list(
        set(user_skills) &
        set(job_skills)
    )

    # ==========================
    # Skill Score (50%)
    # ==========================

    if len(job_skills) == 0:

        skill_score = 0

    else:

        skill_score = (
            len(matched_skills)
            /
            len(job_skills)
        ) * 100

    # ==========================
    # Education Score (10%)
    # ==========================

    education_score = 50

    user_degree = user_profile.get(
        "degree",
        "unknown"
    ).lower()

    job_degree = job_profile.get(
        "degree",
        "unknown"
    ).lower()

    if job_degree == "unknown":

        education_score = 100

    elif user_degree == job_degree:

        education_score = 100

    # ==========================
    # Experience Score (20%)
    # ==========================

    user_exp = user_profile.get(
        "experience",
        0
    )

    required_exp = job_profile.get(
        "experience",
        0
    )

    if user_exp >= required_exp:

        experience_score = 100

    elif required_exp <= 2:

        experience_score = 85

    else:

        experience_score = max(
            20,
            100 - ((required_exp - user_exp) * 20)
        )

    # ==========================
    # Resume Completeness (10%)
    # ==========================

    completeness = 0

    if len(user_skills) >= 5:
        completeness += 40

    if user_profile.get("degree") != "unknown":
        completeness += 30

    if user_profile.get("experience", 0) >= 0:
        completeness += 30

    completeness_score = completeness

    # ==========================
    # Keyword Score (10%)
    # ==========================

    keywords = [

        "python",

        "java",

        "sql",

        "react",

        "django",

        "aws",

        "machine learning",

        "postgresql",

        "spring",

        "docker",

        "git"

    ]

    keyword_match = len(

        set(user_skills)

        &

        set(keywords)

    )

    keyword_score = min(
        keyword_match * 10,
        100
    )

    # ==========================
    # Final Weighted Score
    # ==========================

    final_score = (

        skill_score * 0.50 +

        experience_score * 0.20 +

        education_score * 0.10 +

        completeness_score * 0.10 +

        keyword_score * 0.10

    )

    return round(final_score)


# ==========================
# Missing Skills
# ==========================

def missing_skills(

    user_skills,

    job_skills

):

    user_skills = [

        skill.lower().strip()

        for skill in user_skills

    ]

    job_skills = [

        skill.lower().strip()

        for skill in job_skills

    ]

    return sorted(

        list(

            set(job_skills)

            -

            set(user_skills)

        )

    )


# ==========================
# Matched Skills
# ==========================

def matched_skills(

    user_skills,

    job_skills

):

    user_skills = [

        skill.lower().strip()

        for skill in user_skills

    ]

    job_skills = [

        skill.lower().strip()

        for skill in job_skills

    ]

    return sorted(

        list(

            set(user_skills)

            &

            set(job_skills)

        )

    )


# ==========================
# Recommendation
# ==========================

def get_recommendation(score):

    if score >= 90:

        return "Highly Recommended"

    elif score >= 75:

        return "Recommended"

    elif score >= 60:

        return "Average Match"

    else:

        return "Not Suitable"