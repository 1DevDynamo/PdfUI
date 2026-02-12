import json
import io
from core.pdf_loader import extract_text


class JobDescription:
    def __init__(self, file):
        # JSON Job Description
        if file.type == "application/json":
            data = json.load(io.TextIOWrapper(file, encoding="utf-8"))

        # PDF Job Description
        elif file.type == "application/pdf":
            text = extract_text(file)
            data = {
                "title": "Unknown",
                "required_skills": [],
                "preferred_skills": [],
                "min_experience": 0,
                "description": text
            }

        else:
            raise ValueError("Job description must be JSON or PDF")

        self.title = data.get("title", "")
        self.required_skills = [s.lower() for s in data.get("required_skills", [])]
        self.preferred_skills = [s.lower() for s in data.get("preferred_skills", [])]
        self.min_experience = data.get("min_experience", 0)
        self.description = data.get("description", "")
