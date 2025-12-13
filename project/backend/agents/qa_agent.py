# backend/agents/qa_agent.py

from project.backend.rag.retriever import Retriever
from project.backend.llm import chat_messages
from project.backend.rag.store import load_faiss
from project.backend.rag.embedder import Embedder

PROMPT_TEMPLATE = """
You are CodeDoc, an assistant that answers developer questions based on provided code context.
Use ONLY the provided CONTEXT chunks to answer. If the answer is not present, say "I couldn't find that in the codebase."

CONTEXT:
{context}

QUESTION:
{question}

Answer concisely and point to file paths if relevant.
"""

class QAAgent:
    def __init__(self):
        self.retriever = Retriever()
        self.embedder = Embedder()

    
    def answer(self, question: str, top_k: int = 4):
        if len(question.split()) <= 2:
            resp = chat_messages([{"role": "user", "content": question}])
            return self._extract_llm_response(resp)

        # ------------------------------------------------------------------
        # 1) CHECK IF FAISS INDEX EXISTS → If not, fallback to normal chat
        # ------------------------------------------------------------------
        try:
            load_faiss()  # will raise if FAISS index does not exist
            rag_available = True
        except Exception:
            rag_available = False

        # ------------------------------------------------------------------
        # 2) If FAISS not built yet → normal conversation
        # ------------------------------------------------------------------
        if not rag_available:
            resp = chat_messages([{"role": "user", "content": question}])
            return self._extract_llm_response(resp)

        # ------------------------------------------------------------------
        # 3) FAISS exists → Normal RAG pipeline
        # ------------------------------------------------------------------
        results = self.retriever.retrieve(question, top_k=top_k)

        if not results:
            # No context? → fall back
            resp = chat_messages([{"role": "user", "content": question}])
            return self._extract_llm_response(resp)

        # ------------------------------------------------------------------
        # 4) Build context for prompt
        # ------------------------------------------------------------------
        context_parts = []
        for r in results:
            path = r.get("path", "unknown")
            text = r.get("text", "")[:1500]
            context_parts.append(f"==== FILE: {path} ====\n{text}")

        context = "\n\n".join(context_parts)

        prompt = PROMPT_TEMPLATE.format(context=context, question=question)

        # ------------------------------------------------------------------
        # 5) Call LLM
        # ------------------------------------------------------------------
        resp = chat_messages([{"role": "user", "content": prompt}])
        return self._extract_llm_response(resp)


    # ----------------------------------------------------------------------
    # Helper: Extract message from Ollama / LLMService output
    # ----------------------------------------------------------------------
    def _extract_llm_response(self, resp):
        try:
            if isinstance(resp, dict) and "message" in resp:
                return resp["message"].get("content")

            if isinstance(resp, dict) and "choices" in resp:
                return resp["choices"][0]["message"]["content"]

            return str(resp)
        except Exception:
            return str(resp)
