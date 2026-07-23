def missing_skills(
    user_skills,
    job_skills
):

    return list(
        set(job_skills)
        -
        set(user_skills)
    )