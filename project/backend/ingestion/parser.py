# backend/ingestion/parser.py

import os
import re
import json

SUPPORTED_EXTENSIONS = {
    ".py": "python",
    ".js": "javascript",
    ".java": "java",
    ".md": "markdown",
    ".ipynb": "notebook"
}


def detect_language(filepath):
    ext = os.path.splitext(filepath)[1]
    return SUPPORTED_EXTENSIONS.get(ext, None)


# ------------------------------
# PYTHON PARSER
# ------------------------------
def parse_python(text):
    functions = re.findall(r"def\s+([a-zA-Z0-9_]+)\s*\(", text)
    classes = re.findall(r"class\s+([a-zA-Z0-9_]+)\s*[:\(]", text)
    imports = re.findall(r"(?:import|from)\s+[^\n]+", text)
    comments = re.findall(r"#.*", text)
    return {
        "functions": functions,
        "classes": classes,
        "imports": imports,
        "comments": comments
    }


# ------------------------------
# JAVASCRIPT PARSER
# ------------------------------
def parse_js(text):
    functions = re.findall(r"function\s+([a-zA-Z0-9_]+)", text)
    classes = re.findall(r"class\s+([a-zA-Z0-9_]+)", text)
    imports = re.findall(r"import\s+[^\n]+", text)
    comments = re.findall(r"//.*|/\*[\s\S]*?\*/", text)
    return {
        "functions": functions,
        "classes": classes,
        "imports": imports,
        "comments": comments
    }


# ------------------------------
# JAVA PARSER
# ------------------------------
def parse_java(text):
    functions = re.findall(r"\b([a-zA-Z0-9_]+)\s*\(", text)
    classes = re.findall(r"class\s+([a-zA-Z0-9_]+)", text)
    imports = re.findall(r"import\s+[^\n]+", text)
    comments = re.findall(r"//.*|/\*[\s\S]*?\*/", text)
    return {
        "functions": functions,
        "classes": classes,
        "imports": imports,
        "comments": comments
    }


# ------------------------------
# MARKDOWN PARSER (.md)
# ------------------------------
def parse_markdown(text):
    # No AST for markdown — treat entire file as "raw"
    return {
        "functions": [],
        "classes": [],
        "imports": [],
        "comments": [],
        "raw": text
    }


# ------------------------------
# NOTEBOOK PARSER (.ipynb)
# ------------------------------
def parse_notebook(filepath):
    try:
        with open(filepath, "r", encoding="utf-8") as f:
            nb = json.load(f)
    except Exception:
        return None

    code_cells = []
    for cell in nb.get("cells", []):
        if cell.get("cell_type") == "code":
            code_cells.append("".join(cell.get("source", [])))

    full_text = "\n".join(code_cells)

    return {
        "functions": [],
        "classes": [],
        "imports": [],
        "comments": [],
        "raw": full_text
    }


# ------------------------------
# MAIN PARSER
# ------------------------------
def parse_file(filepath):
    lang = detect_language(filepath)
    if not lang:
        return None

    # Notebook is special — must read JSON, not plain text
    if lang == "notebook":
        ast_data = parse_notebook(filepath)
        if not ast_data:
            return None
        return {
            "path": filepath,
            "language": lang,
            "ast_data": ast_data,
            "raw": ast_data["raw"]
        }

    # Normal text-based formats
    try:
        with open(filepath, "r", encoding="utf-8", errors="ignore") as f:
            text = f.read()
    except Exception:
        return None

    if lang == "python":
        ast_data = parse_python(text)
    elif lang == "javascript":
        ast_data = parse_js(text)
    elif lang == "java":
        ast_data = parse_java(text)
    elif lang == "markdown":
        ast_data = parse_markdown(text)
    else:
        return None

    return {
        "path": filepath,
        "language": lang,
        "ast_data": ast_data,
        "raw": text
    }


def parse_repository(repo_path):
    parsed_files = []

    for root, dirs, files in os.walk(repo_path):
        for file in files:
            filepath = os.path.join(root, file)
            lang = detect_language(filepath)
            if lang:
                print(f"Parsing {filepath} ({lang})")
                result = parse_file(filepath)
                if result and result.get("raw", "").strip():
                    parsed_files.append(result)

    return parsed_files
