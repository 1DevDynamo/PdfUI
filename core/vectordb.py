import chromadb
from core.embeddings import model


class VectorDB:
    def __init__(self):
        self.client = chromadb.Client()
        self.collection = self.client.get_or_create_collection("pdf_chunks")

    def add_chunks(self, chunks):
        texts = [c["text"] for c in chunks]
        metadatas = [{"section": c["section"]} for c in chunks]
        ids = [c["chunk_id"] for c in chunks]

        embeddings = model.encode(texts).tolist()

        self.collection.add(
            documents=texts,
            metadatas=metadatas,
            embeddings=embeddings,
            ids=ids
        )

    def query(self, question: str, k: int = 5):
        query_embedding = model.encode(question).tolist()

        return self.collection.query(
            query_embeddings=[query_embedding],
            n_results=k
        )

    def reset(self):
        self.client.delete_collection("pdf_chunks")
        self.collection = self.client.get_or_create_collection("pdf_chunks")
