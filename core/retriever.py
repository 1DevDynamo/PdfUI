from core.vectordb import VectorDB

class Retriever:
    def __init__(self):
        self.db = VectorDB()

    def retrieve(self, question: str, k: int = 5):
        question = rewrite_query(question)
        results = self.db.query(question, k)

        documents = results["documents"][0]
        metadatas = results["metadatas"][0]

        return documents, metadatas


def rewrite_query(q):
    mapping = {
        "project": "projects academic relevant",
        "qualification": "education academic",
        "job": "experience work",
        "internship": "experience",
        "college": "education",
        "school": "education"
    }

    for k, v in mapping.items():
        if k in q.lower():
            q = q + " " + v
    return q
