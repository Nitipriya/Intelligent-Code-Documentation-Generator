# backend/rag/retriever.py
from .embedder import Embedder
from .store import search_index

class Retriever:
    def __init__(self, embedder: Embedder = None):
        self.embedder = embedder or Embedder()

    def retrieve(self, query: str, top_k: int = 5):
        vecs = self.embedder.embed_texts([query])
        qvec = vecs[0]
        results = search_index(qvec, top_k=top_k)
        return results
