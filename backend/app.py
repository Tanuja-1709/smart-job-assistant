from fastapi import FastAPI, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

import shutil
import re

from services.skill_extractor import extract_skills
from services.resume_parser import extract_resume_text
from services.profile_parser import extract_profile
from services.matcher import calculate_match, missing_skills
from services.difficulty_predictor import predict

app = FastAPI()

# ===========================================
# CORS
# ===========================================

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)

# ===========================================
# GLOBAL STORAGE
# ===========================================

USER_SKILLS = []

USER_PROFILE = {}

ANALYZED_JOBS = []

# ===========================================
# HOME
# ===========================================

@app.get("/")
def home():

    return {

        "message": "Smart Job Assistant API Running",

        "version": "2.0"

    }

# ===========================================
# UPLOAD RESUME
# ===========================================

@app.post("/upload_resume")
async def upload_resume(file: UploadFile = File(...)):

    global USER_SKILLS
    global USER_PROFILE

    file_path = file.filename

    with open(file_path, "wb") as buffer:

        shutil.copyfileobj(
            file.file,
            buffer
        )

    resume_text = extract_resume_text(file_path)

    USER_SKILLS = extract_skills(
        resume_text
    )

    USER_PROFILE = extract_profile(
        resume_text
    )

    print("\n===============================")
    print("RESUME UPLOADED")
    print("===============================")
    print("PROFILE :", USER_PROFILE)
    print("SKILLS  :", USER_SKILLS)

    return {

        "message": "Resume Uploaded",

        "skills": USER_SKILLS,

        "profile": USER_PROFILE

    }

# ===========================================
# REQUEST MODEL
# ===========================================

class JobData(BaseModel):

    title: str

    description: str

    company: str = ""

    location: str = ""

    experience: str = ""

    salary: str = ""

    resume_skills: list = []

# ===========================================
# HELPERS
# ===========================================

def extract_experience(text):

    text = text.lower()

    match = re.search(r'(\d+)\+?\s*(year|years)', text)

    if match:

        return int(match.group(1))

    return 0


def calculate_apply_confidence(score):

    confidence = score

    if score >= 90:

        confidence += 6

    elif score >= 80:

        confidence += 5

    elif score >= 70:

        confidence += 4

    elif score >= 60:

        confidence += 2

    return min(confidence,100)
# ===========================================
# ANALYZE JOB
# ===========================================

@app.post("/analyze")
def analyze(job: JobData):

    global ANALYZED_JOBS

    print("\n==============================")
    print("NEW JOB ANALYSIS")
    print("==============================")

    # ---------------------------------------
    # Resume Skills
    # ---------------------------------------

    user_skills = job.resume_skills if job.resume_skills else USER_SKILLS

    print("USER SKILLS:", user_skills)

    # ---------------------------------------
    # Extract Job Skills
    # ---------------------------------------

    job_skills = extract_skills(job.description)

    print("JOB SKILLS:", job_skills)

    # ---------------------------------------
    # Job Profile
    # ---------------------------------------

    job_profile = extract_profile(job.description)

    print("JOB PROFILE:", job_profile)

    # ---------------------------------------
    # Match Score
    # ---------------------------------------

    score = calculate_match(
        user_skills,
        job_skills,
        USER_PROFILE,
        job_profile
    )

    print("MATCH SCORE:", score)

    # ---------------------------------------
    # Missing / Matched Skills
    # ---------------------------------------

    gap = missing_skills(user_skills, job_skills)

    matched_skills = list(
        set(user_skills) &
        set(job_skills)
    )

    # ---------------------------------------
    # Difficulty
    # ---------------------------------------

    difficulty = predict(job.description)

    # ---------------------------------------
    # Company
    # ---------------------------------------

    company = job.company

    if not company:

        company_patterns = [
            r"Company\s*:\s*(.*)",
            r"Organization\s*:\s*(.*)",
            r"Employer\s*:\s*(.*)"
        ]

        for p in company_patterns:

            m = re.search(p, job.description, re.I)

            if m:
                company = m.group(1).strip()
                break

    if not company:
        company = "Not Available"

    # ---------------------------------------
    # Location
    # ---------------------------------------

    location = job.location

    if not location:

        cities = [
            "Hyderabad",
            "Bangalore",
            "Chennai",
            "Pune",
            "Mumbai",
            "Delhi",
            "Noida",
            "Gurgaon",
            "Remote"
        ]

        for city in cities:

            if city.lower() in job.description.lower():

                location = city
                break

    if not location:
        location = "Not Available"

    # ---------------------------------------
    # Experience
    # ---------------------------------------

    experience_required = job.experience

    if not experience_required:

        exp = extract_experience(job.description)

        if exp == 0:
            experience_required = "Fresher"
        else:
            experience_required = f"{exp}+ Years"

    # ---------------------------------------
    # Salary
    # ---------------------------------------

    salary = job.salary

    if not salary:

        salary_patterns = [

            r'₹\s?[\d.,]+\s?[-–]\s?₹?\s?[\d.,]+\s?(LPA|Lakhs?)',

            r'₹\s?[\d.,]+\s?(LPA|Lakhs?)',

            r'\d+\s?-\s?\d+\s?LPA',

            r'\d+\s?LPA'

        ]

        for pattern in salary_patterns:

            match = re.search(pattern, job.description, re.I)

            if match:

                salary = match.group(0)
                break

    if not salary:
        salary = "Not Available"

    # ---------------------------------------
    # Fresher Friendly
    # ---------------------------------------

    fresher_friendly = False

    text = job.description.lower()

    if (
        "fresher" in text or
        "freshers" in text or
        "0-2" in text or
        "0 to 2" in text or
        "0 year" in text or
        "graduate" in text or
        "entry level" in text
    ):
        fresher_friendly = True

    # ---------------------------------------
    # Recommendation
    # ---------------------------------------

    if score >= 90:

        recommendation = "Highly Recommended"

    elif score >= 75:

        recommendation = "Recommended"

    elif score >= 60:

        recommendation = "Good Match"

    else:

        recommendation = "Average Match"

    # ---------------------------------------
    # Apply Confidence
    # ---------------------------------------

    apply_confidence = calculate_apply_confidence(score)

    # ---------------------------------------
    # AI Insights
    # ---------------------------------------

    insights = []

    if len(matched_skills) >= 6:

        insights.append("Excellent technical alignment")

    elif len(matched_skills) >= 3:

        insights.append("Good technical skill match")

    else:

        insights.append("Limited technical overlap")

    if fresher_friendly:

        insights.append("Suitable for freshers")

    if gap:

        insights.append(
            f"Improve {', '.join(gap[:3])}"
        )

    if difficulty == "Easy":

        insights.append("Easy hiring process expected")

    elif difficulty == "Medium":

        insights.append("Prepare DSA and interviews")

    else:

        insights.append("Competitive opportunity")

    if apply_confidence >= 90:

        insights.append("Strongly recommended to apply")

    # ---------------------------------------
    # Store History
    # ---------------------------------------

    job_data = {

        "title": job.title,
        "company": company,
        "location": location,
        "salary": salary,
        "match_score": score,
        "recommendation": recommendation,
        "difficulty": difficulty,
        "matched_skills": matched_skills,
        "missing_skills": gap,
        "experience_required": experience_required,
        "apply_confidence": apply_confidence,
        "fresher_friendly": fresher_friendly

    }

    ANALYZED_JOBS.append(job_data)

    # ---------------------------------------
    # Response
    # ---------------------------------------

    return {

        "title": job.title,

        "company": company,

        "location": location,

        "salary": salary,

        "match_score": score,

        "recommendation": recommendation,

        "difficulty": difficulty,

        "matched_skills": matched_skills,

        "missing_skills": gap,

        "experience_required": experience_required,

        "apply_confidence": apply_confidence,

        "fresher_friendly": fresher_friendly,

        "job_profile": job_profile,

        "job_skills": job_skills,

        "ai_insights": insights

    }

# ===========================================
# USER SKILLS
# ===========================================

@app.get("/skills")
def skills():

    return {

        "skills": USER_SKILLS,

        "profile": USER_PROFILE

    }


# ===========================================
# USER PROFILE
# ===========================================

@app.get("/profile")
def profile():

    return USER_PROFILE


# ===========================================
# JOB HISTORY
# ===========================================

@app.get("/jobs")
def jobs():

    return {

        "count": len(ANALYZED_JOBS),

        "jobs": ANALYZED_JOBS

    }


# ===========================================
# ANALYTICS
# ===========================================

@app.get("/analytics")
def analytics():

    total_jobs = len(ANALYZED_JOBS)

    if total_jobs == 0:

        return {

            "total_jobs": 0,

            "recommended_jobs": 0,

            "high_match_jobs": 0,

            "fresher_jobs": 0,

            "average_match": 0,

            "average_confidence": 0,

            "top_skills": []

        }

    # -----------------------------
    # Recommended Jobs
    # -----------------------------

    recommended_jobs = len([

        job

        for job in ANALYZED_JOBS

        if job["match_score"] >= 75

    ])

    # -----------------------------
    # High Match Jobs
    # -----------------------------

    high_match_jobs = len([

        job

        for job in ANALYZED_JOBS

        if job["match_score"] >= 90

    ])

    # -----------------------------
    # Fresher Jobs
    # -----------------------------

    fresher_jobs = len([

        job

        for job in ANALYZED_JOBS

        if job["fresher_friendly"]

    ])

    # -----------------------------
    # Average Match
    # -----------------------------

    average_match = round(

        sum(

            job["match_score"]

            for job in ANALYZED_JOBS

        ) / total_jobs

    )

    # -----------------------------
    # Average Confidence
    # -----------------------------

    average_confidence = round(

        sum(

            job["apply_confidence"]

            for job in ANALYZED_JOBS

        ) / total_jobs

    )

    # -----------------------------
    # Most Matched Skills
    # -----------------------------

    skill_frequency = {}

    for job in ANALYZED_JOBS:

        for skill in job["matched_skills"]:

            skill_frequency[skill] = (

                skill_frequency.get(skill, 0)

                + 1

            )

    top_skills = sorted(

        skill_frequency.items(),

        key=lambda x: x[1],

        reverse=True

    )

    top_skills = top_skills[:10]

    return {

        "total_jobs": total_jobs,

        "recommended_jobs": recommended_jobs,

        "high_match_jobs": high_match_jobs,

        "fresher_jobs": fresher_jobs,

        "average_match": average_match,

        "average_confidence": average_confidence,

        "top_skills": top_skills

    }


# ===========================================
# BACKEND STATUS
# ===========================================

@app.get("/status")
def status():

    return {

        "backend": "running",

        "version": "2.0",

        "resume_uploaded": len(USER_SKILLS) > 0,

        "skills_loaded": len(USER_SKILLS),

        "jobs_analyzed": len(ANALYZED_JOBS),

        "profile_loaded": USER_PROFILE != {}

    }