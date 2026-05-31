from fastapi import FastAPI, UploadFile, File, Form
from pypdf import PdfReader
import re
from ai_analyzer import analyze_resume_with_ai
from rag import ask_resume, load_resume, analyze_job_fit
from pydantic import BaseModel
from dotenv import load_dotenv
import os
from typing import Optional


load_dotenv()
app = FastAPI()


skills = [
    "python",
    "fastapi",
    "machine learning",
    "deep learning",
    "docker",
    "git",
    "sql",
    "langchain",
    "tensorflow",
    "opencv"
]


def clean_text(text):

    text = text.replace("\n", " ")

    text = re.sub(r"\s+", " ", text)

    return text.strip()


def normalize_text(text):

    if text is None:
        return ""

    text = text.lower()

    text = text.replace(" ", "")

    return text


def extract_skills(text):

    normalized_text = normalize_text(text)

    skills_found = []

    for skill in skills:

        normalized_skill = skill.lower().replace(" ", "")

        if normalized_skill in normalized_text:
            skills_found.append(skill)

    return skills_found

class JobFitRequest(BaseModel):
    job_description: str


@app.get("/")
def home():
    return {"message": "Resume Screening Agent API"}


@app.post("/analyze-resume")
async def analyze_resume(
    file: UploadFile = File(...),
    jd_text: Optional[str] = Form(None)
):

    reader = PdfReader(file.file)

    resume_text = ""

    for page in reader.pages:

        page_text = page.extract_text()

        if page_text:
            resume_text += page_text

    resume_text = clean_text(resume_text)
    load_resume(resume_text)
    ai_analysis = analyze_resume_with_ai(
    resume_text,
    jd_text
)

    resume_skills = extract_skills(resume_text)

    jd_skills = extract_skills(jd_text)

    matched_skills = []

    missing_skills = []

    for skill in jd_skills:

        if skill in resume_skills:
            matched_skills.append(skill)

        else:
            missing_skills.append(skill)

    total_required = len(jd_skills)

    if total_required > 0:
        match_score = round(
            (len(matched_skills) / total_required) * 100,
            2
        )
    else:
        match_score = 0

    if match_score >= 80:
        recommendation = "Excellent Match"

    elif match_score >= 60:
        recommendation = "Good Match"

    elif match_score >= 40:
        recommendation = "Moderate Match"

    else:
        recommendation = "Weak Match"

    return {
    "filename": file.filename,
    "resume_skills": resume_skills,
    "jd_skills": jd_skills,
    "matched_skills": matched_skills,
    "missing_skills": missing_skills,
    "match_score": match_score,
    "recommendation": recommendation,
    "ai_analysis": ai_analysis
}

@app.post("/analyze-fit")
def analyze_fit(data: JobFitRequest):

    result = analyze_job_fit(
        data.job_description
    )

    return {
        "analysis": result
    }

class QuestionRequest(BaseModel):
    question: str

@app.post("/ask-resume")
def ask_resume_api(data: QuestionRequest):

    answer = ask_resume(
        data.question
    )

    return {
        "question": data.question,
        "answer": answer
    }

