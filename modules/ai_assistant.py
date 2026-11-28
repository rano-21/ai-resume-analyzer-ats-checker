import os
import time
from dotenv import load_dotenv
from google import genai

load_dotenv()

PRIMARY_MODEL = "gemini-3.5-flash-lite"
FALLBACK_MODEL = "gemini-3.6-flash"


def _call_gemini_with_retry(client, prompt, max_attempts=3):
    models_to_try = [PRIMARY_MODEL, FALLBACK_MODEL]
    last_error = None

    for model_name in models_to_try:
        for attempt in range(1, max_attempts + 1):
            try:
                response = client.models.generate_content(
                    model=model_name,
                    contents=prompt,
                )
                if response and response.text:
                    return response.text
                last_error = "Model returned an empty response."
            except Exception as exc:
                last_error = exc
                err_str = str(exc)
                if "503" in err_str or "UNAVAILABLE" in err_str:
                    if attempt < max_attempts:
                        time.sleep(1.5 * attempt)
                        continue
                break

    raise RuntimeError(f"All model attempts failed. Last error: {last_error}")


def is_ai_configured():
    return bool(os.getenv("GEMINI_API_KEY", "").strip())


def generate_resume_feedback(resume_text, ats_result, job_description=""):
    load_dotenv()
    api_key = os.getenv("GEMINI_API_KEY", "").strip()
    if not api_key:
        return "GEMINI_API_KEY is missing. Check your .env file in the resumeIQ folder."

    client = genai.Client(api_key=api_key)

    prompt = f"""
You are a helpful career and resume coach. Review this candidate's resume and rule-based ATS analysis.
Give clear, actionable feedback with:
1. Top 3 improved bullet points using strong action verbs and measurable impact.
2. Specific phrasing or section improvements based on the ATS score and suggestions.
3. Tailoring tips if a job description is provided.

ATS Score: {ats_result.get('ats_score', 0)} / 100
Rule-based Suggestions: {ats_result.get('suggestions', [])}
Job Description: {job_description.strip() if job_description else "Not provided"}

Resume Text:
{resume_text[:6000]}
""".strip()

    try:
        return _call_gemini_with_retry(client, prompt)
    except Exception as exc:
        return f"Could not generate AI feedback right now: {exc}"


def generate_improved_resume(resume_text, ats_result, job_description=""):
    load_dotenv()
    api_key = os.getenv("GEMINI_API_KEY", "").strip()
    if not api_key:
        return "GEMINI_API_KEY is missing. Check your .env file in the resumeIQ folder."

    client = genai.Client(api_key=api_key)

    prompt = f"""
You are an expert ATS resume writer. Rewrite and upgrade the candidate's uploaded resume into a clean, professional, ATS-friendly resume in Markdown format.

Strict Rules:
- Keep ALL real facts, names, contact details, dates, degrees, colleges, companies, projects, and certifications strictly truthful to the uploaded resume. NEVER invent fake experience, companies, degrees, or metrics.
- Strengthen weak bullet points using strong action verbs, clear technical details, and impact-focused phrasing.
- Organize into clear standard ATS sections: Header (Name & Contact Info), Professional Summary, Technical & Soft Skills, Projects, Experience (if present), Education, Certifications, and Achievements (include only sections relevant to the candidate).
- If a Job Description is provided, naturally highlight matching skills and tailor the summary and bullet phrasing toward that role without fabricating skills the candidate doesn't have.
- Output ONLY the clean resume in Markdown—no introductory chatter or closing commentary.

ATS Score: {ats_result.get('ats_score', 0)} / 100
ATS Suggestions to Address: {ats_result.get('suggestions', [])}
Target Job Description: {job_description.strip() if job_description else "Not provided"}

Original Uploaded Resume:
{resume_text[:7000]}
""".strip()

    try:
        return _call_gemini_with_retry(client, prompt)
    except Exception as exc:
        return f"Could not generate improved resume right now: {exc}"

def generate_job_match_advice(resume_text, job_description, match_result=None):
    load_dotenv()
    api_key = os.getenv("GEMINI_API_KEY", "").strip()
    if not api_key:
        return "GEMINI_API_KEY is missing. Check your .env file in the resumeIQ folder."

    if not job_description or not job_description.strip():
        return "Please paste a job description first so the AI Job Match Advisor can evaluate your fit."

    client = genai.Client(api_key=api_key)

    match_pct = match_result.get("match_percentage", "N/A") if match_result else "N/A"
    matched_skills = match_result.get("matched_skills", []) if match_result else []
    missing_skills = match_result.get("missing_skills", []) if match_result else []

    prompt = f"""
You are an insightful technical career and hiring advisor. Evaluate how well the candidate's resume matches the target job description.
Be honest, encouraging, and practical. Structure your response clearly with:
1. **Fit Verdict & Alignment Summary**: How well the candidate's background fits the role and where their strongest leverage is (without inventing experience or skills not present).
2. **Priority Skill Gaps & How to Bridge Them**: Focus on the most important missing skills or role requirements and give concrete, realistic ways to demonstrate or learn them quickly.
3. **Resume Tailoring & Positioning Tips**: Specific ways to reframe existing projects, coursework, or experience to speak directly to this job description truthfully.
4. **Likely Interview Focus Areas**: 4-5 targeted questions or topics likely to come up for this role based on the resume and job description.

Rule-Based Match Percentage: {match_pct}%
Matched Skills (Rule-Based): {matched_skills}
Missing Skills (Rule-Based): {missing_skills}

Job Description:
{job_description.strip()[:5000]}

Candidate Resume:
{resume_text[:6000]}
""".strip()

    try:
        return _call_gemini_with_retry(client, prompt)
    except Exception as exc:
        return f"Could not generate job match advice right now: {exc}"