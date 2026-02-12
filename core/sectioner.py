import re
from typing import Dict, List


SECTION_HEADERS = {
    "skills": ["skills", "key skills", "technical expertise", "technical skills", "core competencies", "tools"],
    "experience": ["experience", "work experience", "professional experience", "internship"],
    "projects": ["projects", "academic projects", "relevant projects","project"],
    "education": ["education", "academic background","qualification","qualifications"],
    "certifications": ["certifications", "certificates"],
    "coursework": ["relevant coursework", "coursework"]
}


def normalize_text(text: str) -> str:
    text = re.sub(r"\n{2,}", "\n", text)
    text = re.sub(r"[ \t]+", " ", text)
    return text.strip()


# Section Detection
def detect_sections(text: str) -> Dict[str, List[str]]:
    # Rule based section detection.
    # Initialize sections with an extra 'general' section for content before any header
    sections = {key: [] for key in SECTION_HEADERS.keys()}
    sections["general"] = []

    current_section = "general"

    for line in text.split("\n"):
        clean_line = line.strip().lower()

        if not clean_line:
            continue

        # Detect section headers
        is_header = False
        for section, headers in SECTION_HEADERS.items():
            # Check for exact match or match with removal of colons/markers
            # Also checking if line is short enough to be a header (e.g. < 6 words)
            if clean_line.replace(":", "") in headers and len(clean_line.split()) < 6:
                current_section = section
                is_header = True
                break

        if not is_header:
            sections[current_section].append(line.strip())

    return sections
