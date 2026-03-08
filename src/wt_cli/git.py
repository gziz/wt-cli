"""Shared Git helper functions."""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path
from typing import Dict, List, Optional, Tuple


def run_git(args: list[str], cwd: Optional[Path] = None) -> Tuple[int, str, str]:
    """Run a git command and return (returncode, stdout, stderr)."""
    result = subprocess.run(
        ["git"] + args,
        text=True,
        capture_output=True,
        cwd=str(cwd) if cwd else None,
        check=False,
    )
    return result.returncode, result.stdout, result.stderr


def ensure_git_repo() -> None:
    code, _, _ = run_git(["rev-parse", "--git-dir"])
    if code != 0:
        print("Error: not inside a git repository.", file=sys.stderr)
        sys.exit(1)


def get_repo_root() -> Path:
    code, out, _ = run_git(["rev-parse", "--show-toplevel"])
    if code != 0:
        print("Error: cannot determine repository root.", file=sys.stderr)
        sys.exit(1)
    return Path(out.strip()).resolve()


def get_repo_name() -> str:
    return get_repo_root().name


def local_branch_exists(branch: str) -> bool:
    code, _, _ = run_git(["rev-parse", "--verify", f"refs/heads/{branch}"])
    return code == 0


def remote_branch_exists(branch: str, remote: str = "origin") -> bool:
    code, _, _ = run_git(["ls-remote", "--exit-code", "--heads", remote, branch])
    return code == 0


def find_worktree_for_branch(branch: str) -> Optional[Path]:
    """Return the worktree path if the branch is already checked out."""
    code, out, _ = run_git(["worktree", "list", "--porcelain"])
    if code != 0:
        return None

    current_path = None
    for line in out.splitlines():
        if line.startswith("worktree "):
            current_path = line.split(" ", 1)[1].strip()
        elif line.startswith("branch "):
            ref = line.split(" ", 1)[1].strip()
            if ref == f"refs/heads/{branch}" and current_path:
                return Path(current_path)

    return None


def list_worktrees() -> List[Dict[str, str]]:
    """Return list of worktree info dicts with keys: path, branch, bare, detached."""
    code, out, _ = run_git(["worktree", "list", "--porcelain"])
    if code != 0:
        return []

    worktrees: List[Dict[str, str]] = []
    current: Dict[str, str] = {}

    for line in out.splitlines():
        if line.startswith("worktree "):
            if current:
                worktrees.append(current)
            current = {"path": line.split(" ", 1)[1].strip()}
        elif line.startswith("branch "):
            ref = line.split(" ", 1)[1].strip()
            current["branch"] = ref.removeprefix("refs/heads/")
        elif line == "bare":
            current["bare"] = "true"
        elif line == "detached":
            current["detached"] = "true"

    if current:
        worktrees.append(current)

    return worktrees


def is_worktree_clean(path: Path) -> bool:
    code, out, _ = run_git(["status", "--porcelain"], cwd=path)
    if code != 0:
        return False
    return out.strip() == ""
