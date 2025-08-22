import os
import json
from dotenv import load_dotenv
from openai import OpenAI  # ✅ Import OpenAI instead of Together

# Load environment variables from .env file
load_dotenv()

# --- Configuration for OpenRouter ---
# ✅ Use the OpenAI client, configured for OpenRouter
client = OpenAI(
  base_url="https://openrouter.ai/api/v1",
  api_key=os.getenv("OPENROUTER_API_KEY"),
)

# ✅ Using a standard high-quality model available on OpenRouter
MODEL_NAME = "meta-llama/llama-3-70b-instruct"

def build_prompt(jd_text: str, resume_text: str) -> str:
    # This prompt is excellent, no changes needed here.
    return f"""
You are a highly intelligent and context-aware Applicant Tracking System (ATS) scoring engine.

Your job is to deeply understand both the Job Description and the Resume provided below.

Do not rely on keyword matching. Instead, evaluate based on semantic meaning, conceptual relevance, implied knowledge, and transferable skills.

Focus on the intent, roles, responsibilities, and depth of experience to determine alignment between the resume and job description.

For example:
- "CI/CD" ≈ "CI/CD pipelines"
- "Structured Query Language" ≈ "SQL"
- "Backend Engineer" ≈ "Software Engineer with backend focus"

### Rules:
1. Understand the intent and context behind each skill or experience.
2. Compare responsibilities, skills, and experiences semantically, not just exact match.
3. Give an honest, unbiased match **score (0–100)** based on how closely the resume fits the job.
4. Provide **detailed feedback**.
5. Provide a **list of important keywords or concepts missing** in the resume compared to the JD.

Respond ONLY in this strict JSON format:
{{
  "score": <number>,
  "feedback": "<string>",
  "missing": [<list of missing keywords or concepts>]
}}

### Job Description:
\"\"\"
{jd_text}
\"\"\"

### Resume:
\"\"\"
{resume_text}
\"\"\"
"""

def score_resume(jd_text: str, resume_text: str) -> dict:
    prompt = build_prompt(jd_text, resume_text)

    try:
        # ✅ The API call structure is identical, just using the new client and model
        response = client.chat.completions.create(
            model=MODEL_NAME,
            messages=[{"role": "user", "content": prompt}],
            temperature=0.3,
            response_format={"type": "json_object"}, # Enforce JSON output
        )

        content = response.choices[0].message.content.strip()
        
        # Debug: Print response before loading
        print("=== Raw Model Response ===")
        print(content)
        
        return json.loads(content)

    except Exception as e:
        print(f"An error occurred: {str(e)}") # It's good practice to log the error
        return {
            "score": 0,
            "feedback": f"Could not parse response properly. Error: {str(e)}",
            "missing": [],
        }

# The helper functions below are not used by score_resume but are kept for completeness.
# They can be removed if you are only relying on the LLM's "missing" list.
def extract_phrases(text: str) -> list[str]:
    return [phrase.strip().lower() for phrase in text.split(",")]

def find_missing_keywords(jd_text: str, resume_text: str) -> list[str]:
    jd_phrases = extract_phrases(jd_text)
    resume_text_lower = resume_text.lower()
    missing = []
    for phrase in jd_phrases:
        if phrase not in resume_text_lower:
            keywords = phrase.split()
            if not any(word in resume_text_lower for word in keywords):
                missing.append(phrase)
    return missing