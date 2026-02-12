from typing import List, Dict
import re
from core.sectioner import detect_sections


def clean_bullets(text: str) -> str:
    text = re.sub(r"^[•\-–—]\s*", "", text, flags=re.MULTILINE)
    return text



def chunk_sections(sections: Dict[str, List[str]],max_words: int = 150,overlap: int = 30,) -> List[Dict]:

    chunks = []

    for section, lines in sections.items():
        if not lines:                            # Skips empty sections
            continue

        text = "\n".join(lines)
        text = clean_bullets(text)
        words = text.split()

        if not words:
            continue

        start = 0
        chunk_id = 0

        while start < len(words):
            end = start + max_words
            chunk_words = words[start:end]
            chunk_text = " ".join(chunk_words)

            chunks.append({
                    "text": chunk_text,
                    "section": section,
                    "chunk_id": f"{section}_{chunk_id}",
            })

            chunk_id += 1
            start = end - overlap

    return chunks


def process_document(text: str) -> List[Dict]:
    sections = detect_sections(text)
    return chunk_sections(sections)
