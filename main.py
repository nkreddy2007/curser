from fastapi import FastAPI
from pydantic import BaseModel
from fastapi.middleware.cors import CORSMiddleware

# ✅ Updated imports for the new flat structure
from scorer import score_resume
from schemas import ATSRequest

app = FastAPI(
    title="Resume ATS Scorer API",
    description="An API to score a resume against a job description.",
    version="1.0.0"
)

# CORS configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["GET", "POST"],
    allow_headers=["*"],
)

@app.post("/score")
def score_endpoint(request: ATSRequest):
    """
    Receives a job description and a resume, and returns an ATS score,
    feedback, and a list of missing keywords.
    """
    result = score_resume(request.jd_text, request.resume_text)
    return result