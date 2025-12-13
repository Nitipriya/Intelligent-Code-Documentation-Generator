# backend/agents/analyzer_agent.py
from project.backend.rag.retriever import Retriever
from project.backend.llm import chat_messages

ANALYZER_PROMPT = """
You are CodeAnalyzer. Based on the following CONTEXT (code snippets and comments),
list possible issues, missing tests, TODOs, and short suggestions for improvement.

CONTEXT:
{context}
"""

class AnalyzerAgent:
    def __init__(self, retriever: Retriever = None):
        self.retriever = retriever or Retriever()

    def analyze(self, top_k: int = 6):
        results = self.retriever.retrieve("TODOs and code quality", top_k=top_k)
        context_texts = []
        for r in results:
            path = r.get("path", "unknown")
            text = r.get("text", "")[:1200]
            context_texts.append(f"==== FILE: {path} ====\n{text}")
        context = "\n\n".join(context_texts)
        prompt = ANALYZER_PROMPT.format(context=context)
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
