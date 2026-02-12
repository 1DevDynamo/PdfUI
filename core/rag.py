from core.retriever import Retriever
from core.llm import ask_gemini

class RAG:
    def __init__(self):
        self.retriever = Retriever()

    def answer(self, question: str, history: list):
        docs, meta = self.retriever.retrieve(question, k=5)

        context = "\n\n".join(docs)

        return ask_gemini(context, question, history)
