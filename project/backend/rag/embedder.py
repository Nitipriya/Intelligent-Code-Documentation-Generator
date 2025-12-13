# backend/rag/embedder.py
from sentence_transformers import SentenceTransformer
from typing import List
import numpy as np

MODEL_NAME = "all-MiniLM-L6-v2"

class Embedder:
    def __init__(self, model_name: str = MODEL_NAME):
        print("Loading embedding model:", model_name)
        self.model = SentenceTransformer(model_name)

    def embed_texts(self, texts: List[str]) -> List[List[float]]:
        # model.encode returns numpy array
        embeddings = self.model.encode(texts, show_progress_bar=False, convert_to_numpy=True)
        # ensure list of lists
        return [emb.tolist() for emb in embeddings]
