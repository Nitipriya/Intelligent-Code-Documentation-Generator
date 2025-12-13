# backend/ingestion/clone.py
import os
import shutil
import stat
from git import Repo
from pathlib import Path

def remove_readonly(func, path, _):
    """Fix Windows read-only permission errors."""
    os.chmod(path, stat.S_IWRITE)
    func(path)

def clone_repo(repo_url: str, base_dir="data"):
    """
    Clone a repo shallowly (depth=1) to avoid .git packfiles.
    Ensures old repo folders are fully deleted on Windows.
    """
    repo_url = repo_url.strip()   

    Path(base_dir).mkdir(parents=True, exist_ok=True)

    repo_name = repo_url.rstrip("/").split("/")[-1].replace(".git", "")
    repo_path = os.path.join(base_dir, repo_name)

    if os.path.exists(repo_path):
        shutil.rmtree(repo_path, onerror=remove_readonly)

    print(f"Cloning {repo_url} into {repo_path} ...")

    Repo.clone_from(repo_url, repo_path, depth=1, no_single_branch=True)

    git_dir = os.path.join(repo_path, ".git")
    if os.path.exists(git_dir):
        shutil.rmtree(git_dir, onerror=remove_readonly)

    return repo_path
