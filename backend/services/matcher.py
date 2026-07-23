def calculate_match(
    user_skills,
    job_skills,
    user_profile,
    job_profile
):

    # Normalize skills
    user_skills = [
        skill.lower().strip()
        for skill in user_skills
    ]

    job_skills = [
        skill.lower().strip()
        for skill in job_skills
    ]

    # ---------- Skill Score ----------
    skill_score = 0

    if len(job_skills) > 0:

        matched = len(
            set(user_skills)
            &
            set(job_skills)
        )

        skill_score = (
            matched /
            len(job_skills)
        ) * 100

    # ---------- Education Score ----------
    education_score = 0

    user_degree = user_profile.get(
        "degree",
        "unknown"
    )

    job_degree = job_profile.get(
        "degree",
        "unknown"
    )

    if (
        user_degree.lower()
        ==
        job_degree.lower()
    ):
        education_score = 100

    # ---------- Experience Score ----------
    required_exp = job_profile.get(
        "experience",
        0
    )

    user_exp = user_profile.get(
        "experience",
        0
    )

    if user_exp >= required_exp:

        experience_score = 100

    elif required_exp <= 2:

        experience_score = 80

    else:

        experience_score = 0

    # ---------- Final Score ----------
    final_score = (

        skill_score * 0.6 +

        education_score * 0.2 +

        experience_score * 0.2

    )

    return round(final_score)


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

    return list(
        set(job_skills)
        -
        set(user_skills)
    )