from dotenv import load_dotenv
import os
import json
import re
import google.generativeai as genai

# ==========================
# Load Environment Variables
# ==========================

load_dotenv()

# ==========================
# Gemini Setup
# ==========================

genai.configure(
    api_key=os.getenv("GEMINI_API_KEY")
)

model = genai.GenerativeModel(
    "gemini-2.5-flash"
)

# ==========================
# AI Resume Analysis
# ==========================

def analyze_resume_with_ai(
    resume_text,
    jd_text
):

    prompt = f"""
You are an expert AI recruiter.

Analyze the candidate resume against the job description.

Resume:
{resume_text}

Job Description:
{jd_text}

Return ONLY valid JSON.

Format:

{{
    "match_score": 0,
    "strengths": [],
    "missing_skills": [],
    "project_evidence": [
        {{
            "project_name": "",
            "reason": ""
        }}
    ],
    "recommendation": ""
}}

Rules:

- match_score must be an integer between 0 and 100
- strengths must be a list of strings
- missing_skills must be a list of strings
- project_evidence must be a list of objects
- recommendation must be a string
- return JSON only
- do not use markdown
- do not wrap JSON in ```json
"""

    response = model.generate_content(
        prompt
    )

    response_text = response.text.strip()

    # Remove markdown if Gemini adds it

    response_text = re.sub(
        r"^```json",
        "",
        response_text
    )

    response_text = re.sub(
        r"^```",
        "",
        response_text
    )

    response_text = re.sub(
        r"```$",
        "",
        response_text
    )

    response_text = response_text.strip()

    try:

        result = json.loads(
            response_text
        )

        return result

    except Exception as e:

        return {
            "error": str(e),
            "raw_response": response.text
        }


# ==========================
# Local Testing
# ==========================

if __name__ == "__main__":

    sample_resume = """
    Python FastAPI LangChain RAG ChromaDB
    Built AI Customer Support Agent
    Built Multi-Agent Research Assistant
    """

    sample_jd = """
    Looking for an LLM Engineer with experience in:
    Python
    FastAPI
    LangChain
    RAG
    ChromaDB
    AI Agents
    Docker
    """

    result = analyze_resume_with_ai(
        sample_resume,
        sample_jd
    )

    print(
        json.dumps(
            result,
            indent=4
        )
    )