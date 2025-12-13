# backend/ingestion/metadata.py
import os
import json
from typing import List, Dict
from pathlib import Path

def build_file_metadata(parsed_file: Dict) -> Dict:
    """
    Convert parser output into clean metadata for each file.
    parsed_file is expected to be dict with keys:
      - language
      - path
      - ast_data (functions/classes/imports/comments)
    """
    ast = parsed_file.get("ast_data", {})
    try:
        with open(parsed_file["path"], "r", encoding="utf-8") as f:
            raw = f.read()
    except Exception:
        raw = ""

    return {
        "path": parsed_file.get("path"),
        "language": parsed_file.get("language"),
        "functions": ast.get("functions", []),
        "classes": ast.get("classes", []),
        "imports": ast.get("imports", []),
        "comments": ast.get("comments", []),
        "raw": raw[:400000]  # cap size to avoid huge JSON
    }


def build_repo_metadata(parsed_files: List[Dict], out_dir: str = "models/metadata") -> str:
    """
    Save metadata for all parsed files into a single JSON and per-file JSON.
    Returns path to main metadata json.
    """
    Path(out_dir).mkdir(parents=True, exist_ok=True)
    all_meta = []
    for pf in parsed_files:
        meta = build_file_metadata(pf)
        all_meta.append(meta)

        # FIX: use safe absolute path instead of relative_to(Path.cwd())
        safe_name = Path(meta["path"]).as_posix().replace("/", "_").replace(":", "")
        perfile = os.path.join(out_dir, f"{safe_name}.json")

        with open(perfile, "w", encoding="utf-8") as f:
            json.dump(meta, f, indent=2)

    main_path = os.path.join(out_dir, "metadata.json")
    with open(main_path, "w", encoding="utf-8") as f:
        json.dump(all_meta, f, indent=2)

    return main_path
