"""wt prune — interactively remove clean git worktrees."""

from __future__ import annotations

import sys
from pathlib import Path

from .git import ensure_git_repo, get_repo_root, is_worktree_clean, list_worktrees, run_git


def confirm(prompt: str) -> bool:
    try:
        reply = input(f"{prompt} [y/N]: ").strip().lower()
    except (KeyboardInterrupt, EOFError):
        print()
        return False
    return reply in {"y", "yes"}


def run_prune(args) -> None:
    ensure_git_repo()
    root = get_repo_root()
    worktrees = list_worktrees()

    candidates = []
    for wt in worktrees:
        path = Path(wt["path"]).resolve()
        if path == root:
            continue
        if not path.exists():
            continue
        if is_worktree_clean(path):
            candidates.append((path, wt.get("branch", "(detached)")))

    if not candidates:
        print("No clean worktrees to remove.")
        return

    print("Clean worktrees:")
    for path, branch in candidates:
        print(f"  {branch:30s} {path}")
    print()

    removed = 0
    for path, branch in candidates:
        if confirm(f"Remove worktree '{branch}' at {path}?"):
            code, _, err = run_git(["worktree", "remove", str(path)])
            if code == 0:
                removed += 1
                print(f"  Removed {branch}")
            else:
                print(f"  Failed: {err.strip()}", file=sys.stderr)

    run_git(["worktree", "prune"])
    print(f"\nDone. Removed {removed} worktree(s).")
