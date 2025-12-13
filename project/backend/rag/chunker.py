# backend/rag/chunker.py
from typing import List, Dict
import math

def chunk_text(text: str, chunk_size: int = 1200, overlap: int = 200) -> List[str]:
    """
    Chunk text into overlapping chunks by characters.
    chunk_size: approx target size in characters.
    overlap: number of chars to overlap between chunks.
    """
    if not text:
        return []
    chunks = []
    start = 0
    text_len = len(text)
    while start < text_len:
        end = start + chunk_size
        chunk = text[start:end]
        chunks.append(chunk)
        if end >= text_len:
            break
        start = end - overlap
    return chunks


def file_to_chunks(file_meta: Dict, chunk_size: int = 1200, overlap: int = 200) -> List[Dict]:
    """
    Given a file metadata object (with 'raw'), return list of chunk dicts
    Each chunk dict contains:
      - chunk_id
      - path
      - language
      - text
      - meta (optional)
    """
    raw = file_meta.get("raw", "")
    base_chunks = chunk_text(raw, chunk_size=chunk_size, overlap=overlap)
    chunks = []
    for i, c in enumerate(base_chunks):
        chunks.append({
            "chunk_id": f"{file_meta['path']}::chunk_{i}",
            "path": file_meta["path"],
            "language": file_meta["language"],
            "text": c
        })
    return chunks
