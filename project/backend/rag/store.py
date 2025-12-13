# backend/rag/store.py
import os
import faiss
import numpy as np
import json
from pathlib import Path
from typing import List, Dict

DEFAULT_DIR = "models"
INDEX_FILE = "models/faiss_index.faiss"
META_FILE = "models/meta_index.json"

def ensure_models_dir():
    Path(DEFAULT_DIR).mkdir(parents=True, exist_ok=True)

def build_faiss_index(embeddings: List[List[float]], metas: List[Dict], index_path: str = INDEX_FILE, meta_path: str = META_FILE):
    """
    embeddings: list of vectors (lists)
    metas: list of metadata dicts aligned with embeddings (e.g., chunk_id, path, text)
    Saves index and meta json.
    """
    ensure_models_dir()
    vecs = np.array(embeddings).astype("float32")
    dim = vecs.shape[1]
    index = faiss.IndexFlatL2(dim)
    index.add(vecs)
    faiss.write_index(index, index_path)
    with open(meta_path, "w", encoding="utf-8") as f:
        json.dump(metas, f, indent=2)
    return index_path, meta_path

def load_faiss(index_path: str = INDEX_FILE, meta_path: str = META_FILE):
    if not os.path.exists(index_path) or not os.path.exists(meta_path):
        raise FileNotFoundError("FAISS index or meta file not found. Run build first.")
    index = faiss.read_index(index_path)
    with open(meta_path, "r", encoding="utf-8") as f:
        metas = json.load(f)
    return index, metas

def search_index(query_vec, top_k: int = 5, index_path: str = INDEX_FILE, meta_path: str = META_FILE):
    index, metas = load_faiss(index_path, meta_path)
    q = np.array([query_vec]).astype("float32")
    D, I = index.search(q, top_k)
    results = []
    for idx in I[0]:
        if idx < len(metas):
            results.append(metas[idx])
    return results
