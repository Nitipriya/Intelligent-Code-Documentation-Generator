# backend/agents/doc_agent.py
from project.backend.rag.retriever import Retriever
from project.backend.llm import chat_messages

DOC_PROMPT = """
You are DocGenerator. Using the below CONTEXT extracted from code files,
generate a clear README.md for the repository including:
- Project summary (1 paragraph)
- Important modules / files (bulleted)
- How to run locally (high level)
- Simple API / usage (if identifiable)
- Suggested next steps / improvements

CONTEXT:
{context}
"""

class DocAgent:
    def __init__(self, retriever: Retriever = None):
        self.retriever = retriever or Retriever()

    def generate_readme(self, top_k: int = 6):
        # We run a lightweight retrieval using a generic query to get representative chunks.
        results = self.retriever.retrieve("project overview code", top_k=top_k)
        context_texts = []
        for r in results:
            path = r.get("path", "unknown")
            text = r.get("text", "")[:1500]
            context_texts.append(f"==== FILE: {path} ====\n{text}")
        context = "\n\n".join(context_texts)
        prompt = DOC_PROMPT.format(context=context)
        messages = [{"role":"user", "content": prompt}]
        resp = chat_messages(messages)
        try:
            if isinstance(resp, dict) and "message" in resp:
                return resp["message"].get("content")
            if isinstance(resp, dict) and "choices" in resp:
                return resp["choices"][0]["message"]["content"]
            return str(resp)
        except Exception:
            return str(resp)
