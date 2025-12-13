# Intelligent Code Documentation Generator

An AI-powered system that automatically generates high-quality documentation from source code repositories using Large Language Models (LLMs), embeddings, and vector search. The project focuses on understanding real-world codebases and producing structured, human-readable documentation.

---

## 🚀 Features

- 🔍 Automatic repository ingestion and code parsing  
- 🧠 LLM-based code understanding and documentation generation  
- 📚 Retrieval-Augmented Generation (RAG) using vector embeddings  
- ⚡ FAISS-powered semantic search over source code  
- 🧩 Agent-based backend architecture (Analyzer, Doc, QA agents)  
- 🖥️ Simple frontend interface for interaction  

---

## 🏗️ Architecture Overview

```
User Query
   ↓
Frontend (UI)
   ↓
Backend API
   ↓
Agents
 ├── Analyzer Agent
 ├── Documentation Agent
 └── Q&A Agent
   ↓
RAG Pipeline
 ├── Code Chunking
 ├── Embedding Generation
 ├── FAISS Vector Store
   ↓
LLM Response
```

---

## 📂 Project Structure

```
code_document_generator/
│
├── frontend/
│   └── app.py
│
├── project/
│   └── backend/
│       ├── agents/
│       ├── ingestion/
│       ├── rag/
│       ├── llm.py
│       └── app.py
│
├── models/
│   ├── faiss_index.faiss
│   └── metadata/
│
├── data/
│   └── requests/        # Sample ingested repository
│
├── requirements.txt
├── .gitignore
└── README.md
```

---

## ⚙️ Tech Stack

- Python  
- FastAPI  
- FAISS  
- Sentence Transformers / Embeddings  
- Large Language Models (LLMs)  
- Agent-based system design  
- Git & GitHub  

---

## ▶️ How to Run Locally

### 1️⃣ Clone the repository
```bash
git clone https://github.com/Nitipriya/Intelligent-Code-Documentation-Generator.git
cd Intelligent-Code-Documentation-Generator
```

### 2️⃣ Create and activate virtual environment
```bash
python -m venv venv
source venv/bin/activate     # Windows: venv\Scripts\activate
```

### 3️⃣ Install dependencies
```bash
pip install -r requirements.txt
```

### 4️⃣ Run backend server
```bash
python project/backend/app.py
```

### 5️⃣ Run frontend
```bash
python frontend/app.py
```

---

## 🎯 Use Cases

- Automatic documentation for large or legacy codebases  
- Faster developer onboarding  
- Code understanding and exploration  
- AI-assisted software engineering workflows  

---

## 🔮 Future Enhancements

- Support for multiple programming languages  
- Improved frontend UI/UX  
- GitHub webhook integration  
- Documentation export (PDF / Markdown)  
- Diagram generation from code structure  

---

## 👩‍💻 Author

**Niti Priya**  

If you find this project useful, please consider giving it a ⭐ on GitHub.
