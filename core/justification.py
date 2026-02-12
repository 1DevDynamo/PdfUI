# core/justification.py
from core.llm import ask_gemini


def justify(job_desc, resume_text, scores):
    context = f"""
Job Title: {job_desc.title}

Required Skills: {job_desc.required_skills}
Preferred Skills: {job_desc.preferred_skills}
Minimum Experience: {job_desc.min_experience} years

Resume:
{resume_text}

Numeric Scores:
Skill: {scores['skill']}
Experience: {scores['experience']}
Semantic: {scores['semantic']}
Final Fit %: {scores['final_percent']}
"""

    question = """
Explain clearly:
1. Why this candidate is suitable or not.
2. Which required skills were found.
3. Which important things are missing.
Do NOT invent anything not present in the resume.
"""

    return ask_gemini(context=context, question=question, history=[])
