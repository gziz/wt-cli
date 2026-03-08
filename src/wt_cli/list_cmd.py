"""wt list — show all worktrees with branch and status."""

from __future__ import annotations

from pathlib import Path

from .git import ensure_git_repo, get_repo_root, is_worktree_clean, list_worktrees


def run_list(args) -> None:
    ensure_git_repo()
    root = get_repo_root()
    worktrees = list_worktrees()

    if not worktrees:
        print("No worktrees found.")
        return

    rows = []
    for wt in worktrees:
        path = Path(wt["path"])
        branch = wt.get("branch", "(detached)")
        is_main = path.resolve() == root

        if is_main:
            status = "main"
        elif not path.exists():
            status = "missing"
        elif is_worktree_clean(path):
            status = "clean"
        else:
            status = "dirty"

        rows.append((branch, str(path), status))

    branch_w = max(len(r[0]) for r in rows)
    path_w = max(len(r[1]) for r in rows)

    header = f"{'Branch':<{branch_w}}  {'Path':<{path_w}}  Status"
    print(header)
    print("-" * len(header))
    for branch, path, status in rows:
        print(f"{branch:<{branch_w}}  {path:<{path_w}}  {status}")
