# 🚀 Smart Job Assistant V2

An AI-powered Chrome Extension that analyzes job postings in real-time and recommends the best opportunities based on your uploaded resume.

Instead of manually checking every job description, Smart Job Assistant instantly calculates your match score, identifies missing skills, predicts job difficulty, and provides AI-powered recommendations directly inside Naukri, LinkedIn, and Indeed.

**🧠 AI Workflow**
Upload Resume
Resume is parsed
Skills are extracted
User profile is generated
Job Description is scraped
Backend analyzes job
Match score is calculated
Missing skills identified
AI insights generated
Results displayed inside browser

**🛠 Tech Stack**
Frontend
HTML
CSS
JavaScript
Chrome Extension Manifest V3
Backend
FastAPI
Python
Pydantic
Storage
Chrome Storage API
**Run FastAPI**
uvicorn app:app --reload

**Backend runs at**

http://127.0.0.1:8000

**Example Output**
Match Score

97%

Recommendation

Highly Recommended

Matched Skills

✔ Python
✔ FastAPI
✔ SQL
✔ React

Missing Skills

✔ Docker
✔ Kubernetes

Apply Confidence

100%
