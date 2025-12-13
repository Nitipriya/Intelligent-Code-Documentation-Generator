# backend/app.py
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import Optional

from project.backend.config import BASE_DATA_DIR

# ingestion imports
from project.backend.ingestion.clone import clone_repo
from project.backend.ingestion.parser import parse_repository
from project.backend.ingestion.metadata import build_repo_metadata

# rag imports
from project.backend.rag.chunker import file_to_chunks
from project.backend.rag.embedder import Embedder
from project.backend.rag.store import build_faiss_index
from project.backend.rag.retriever import Retriever

# agents
from project.backend.agents.qa_agent import QAAgent
from project.backend.agents.doc_agent import DocAgent
from project.backend.agents.analyzer_agent import AnalyzerAgent

app = FastAPI()

# -------------------------------------------
# MODELS
# -------------------------------------------

class IngestRequest(BaseModel):
    repo_url: str
    chunk_size: Optional[int] = 1200
    overlap: Optional[int] = 200

class ChatRequest(BaseModel):
    message: str
    top_k: Optional[int] = 5

# -------------------------------------------
# ENDPOINTS
# -------------------------------------------

@app.get("/health")
def health():
    return {"status": "ok"}


# -------- /ingest (IMPORTANT!) --------
@app.post("/ingest")
def ingest_repo(req: IngestRequest):
    try:
        repo_path = clone_repo(req.repo_url, base_dir="C:\\code_doc_data")

        # Parse Python/JS/Java files
        parsed = parse_repository(repo_path)

        # Save metadata
        meta_path = build_repo_metadata(parsed)

        # Build Chunks
        chunks = []
        for pf in parsed:
            raw_text = pf.get("ast_data", {}).get("raw", "")
            if not raw_text:
                try:
                    with open(pf["path"], "r", encoding="utf-8") as f:
                        raw_text = f.read()
                except:
                    continue

            chunk_list = file_to_chunks(
                {
                    "path": pf["path"],
                    "language": pf["language"],
                    "raw": raw_text
                },
                chunk_size=req.chunk_size,
                overlap=req.overlap
            )
            chunks.extend(chunk_list)

        # Prepare embedding input
        texts = [c["text"] for c in chunks]
        metas = [{"chunk_id": c["chunk_id"], "path": c["path"], "text": c["text"]} for c in chunks]

        if not texts:
            raise HTTPException(status_code=400, detail="No text to index")

        # Embeddings
        embedder = Embedder()
        embeddings = embedder.embed_texts(texts)

        # Build FAISS index
        index_path, meta_json = build_faiss_index(embeddings, metas)

        return {
            "status": "ingested",
            "index": index_path,
            "meta": meta_json
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# -------- /chat --------
@app.post("/chat")
def chat(req: ChatRequest):
    try:
        agent = QAAgent()
        answer = agent.answer(req.message, top_k=req.top_k)
        return {"answer": answer}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# -------- /generate-docs --------
@app.post("/generate-docs")
def generate_docs():
    try:
        agent = DocAgent()
        readme = agent.generate_readme()
        return {"readme": readme}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# -------- /analyze --------
@app.post("/analyze")
def analyze():
    try:
        agent = AnalyzerAgent()
        report = agent.analyze()
        return {"report": report}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
