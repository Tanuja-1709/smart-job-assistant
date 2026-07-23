from fastapi import FastAPI, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

import shutil

from services.skill_extractor import extract_skills
from services.resume_parser import extract_resume_text
from services.profile_parser import extract_profile
from services.matcher import calculate_match, missing_skills
from services.difficulty_predictor import predict

app = FastAPI()

# ==================================
# CORS
# ==================================

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)

# ==================================
# Global Storage
# ==================================

USER_SKILLS = []
USER_PROFILE = {}

ANALYZED_JOBS = []



@app.get("/")
def home():

    return {
        "message": "Smart Job Assistant API Running"
    }

# ==================================
# Upload Resume
# ==================================

@app.post("/upload_resume")
async def upload_resume(
    file: UploadFile = File(...)
):

    global USER_SKILLS
    global USER_PROFILE

    file_path = file.filename

    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(
            file.file,
            buffer
        )

    resume_text = extract_resume_text(
        file_path
    )

    USER_SKILLS = extract_skills(
        resume_text
    )

    USER_PROFILE = extract_profile(
        resume_text
    )

    print("\n========== RESUME UPLOADED ==========")
    print("USER PROFILE:", USER_PROFILE)
    print("USER SKILLS:", USER_SKILLS)

    return {
        "skills": USER_SKILLS,
        "profile": USER_PROFILE
    }

# ==================================
# Request Model
# ==================================

class JobData(BaseModel):

    title: str
    description: str

    resume_skills: list = []

# ==================================
# Analyze Job
# ==================================

@app.post("/analyze")
def analyze(job: JobData):

    global ANALYZED_JOBS
    

    print("\n====================")

    user_skills = job.resume_skills

    if not user_skills:
        user_skills = USER_SKILLS

    print("USER SKILLS:", user_skills)

    job_skills = extract_skills(
        job.description
    )

    print("JOB SKILLS:", job_skills)

    job_profile = extract_profile(
        job.description
    )

    print("JOB PROFILE:", job_profile)

    score = calculate_match(
        user_skills,
        job_skills,
        USER_PROFILE,
        job_profile
    )

    print("MATCH SCORE:", score)

    gap = missing_skills(
        user_skills,
        job_skills
    )

    difficulty = predict(
        job.description
    )

    # Fresher Detection

    fresher_friendly = False

    if "fresher" in job.description.lower():
        fresher_friendly = True

    if job_profile.get("experience", 0) <= 2:
        fresher_friendly = True

    # Recommendation

    if score >= 80:
        recommendation = "Highly Recommended"

    elif score >= 60:
        recommendation = "Recommended"

    elif score >= 40:
        recommendation = "Average Match"

    else:
        recommendation = "Not Suitable"

    print("RECOMMENDATION:", recommendation)

    # Save Job History

    job_data = {

        "title": job.title,

        "match_score": score,

        "difficulty": difficulty,

        "missing_skills": gap,

        "recommendation": recommendation,

        "fresher_friendly": fresher_friendly
    }

    ANALYZED_JOBS.append(job_data)

    
    return {

        "match_score": score,

        "job_skills": job_skills,

        "missing_skills": gap,

        "difficulty": difficulty,

        "fresher_friendly": fresher_friendly,

        "recommendation": recommendation,

        "job_profile": job_profile
    }

# ==================================
# Skills API
# ==================================

@app.get("/skills")
def skills():

    return {

        "skills": USER_SKILLS,

        "profile": USER_PROFILE
    }

# ==================================
# Profile API
# ==================================

@app.get("/profile")
def profile():

    return USER_PROFILE

# ==================================
# Jobs API
# ==================================

@app.get("/jobs")
def jobs():

    return ANALYZED_JOBS

# ==================================
# Analytics API
# ==================================

@app.get("/analytics")
def analytics():

    total_jobs = len(JOB_HISTORY)

    suitable_jobs = len([
        j for j in JOB_HISTORY
        if j["match_score"] >= 60
    ])

    avg_score = 0

    if total_jobs:
        avg_score = round(
            sum(
                j["match_score"]
                for j in JOB_HISTORY
            ) / total_jobs
        )

    return {
        "total_jobs": total_jobs,
        "suitable_jobs": suitable_jobs,
        "average_match": avg_score
    }
# ==================================
# Backend Status
# ==================================

@app.get("/status")
def status():

    return {

        "backend": "running",

        "skills_loaded": len(
            USER_SKILLS
        ),

        "jobs_analyzed": len(
            ANALYZED_JOBS
        )
    }