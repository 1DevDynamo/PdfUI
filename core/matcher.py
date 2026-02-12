# core/matcher.py
import re
from core.embeddings import model
from sklearn.metrics.pairwise import cosine_similarity


class ResumeMatcher:
    def __init__(self, job_desc):
        self.jd = job_desc

    def skill_score(self, resume_text: str):
        text = resume_text.lower()
        matched = [s for s in self.jd.required_skills if s in text]
        return len(matched) / max(len(self.jd.required_skills), 1)

    def extract_years(self, resume_text: str):
        matches = re.findall(r"(\d+)\s*(years|yrs)", resume_text.lower())
        if not matches:
            return 0
        return max(int(m[0]) for m in matches)

    def experience_score(self, resume_text: str):
        if self.jd.min_experience == 0:
            return 1.0
        years = self.extract_years(resume_text)
        return min(years / self.jd.min_experience, 1.0)

    def semantic_score(self, resume_text: str):
        jd_emb = model.encode(self.jd.description)
        res_emb = model.encode(resume_text)
        return cosine_similarity([jd_emb], [res_emb])[0][0]

    def final_score(self, resume_text: str):
        s = self.skill_score(resume_text)
        e = self.experience_score(resume_text)
        sem = self.semantic_score(resume_text)

        final = 0.4 * s + 0.3 * e + 0.3 * sem

        return {
            "skill": round(s, 2),
            "experience": round(e, 2),
            "semantic": round(sem, 2),
            "final_percent": round(final * 100, 2)
        }
