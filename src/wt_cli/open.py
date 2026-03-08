"""wt open — create or open a git worktree for a branch."""

from __future__ import annotations

import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

from .git import (
    ensure_git_repo,
    find_worktree_for_branch,
    get_repo_name,
    get_repo_root,
    local_branch_exists,
    remote_branch_exists,
    run_git,
)


def sanitize_branch_to_slug(branch: str, max_len: int = 80) -> str:
    """Convert a branch name to a filesystem-safe directory name."""
    slug = branch.replace("/", "-")
    slug = re.sub(r"[^a-zA-Z0-9._-]+", "-", slug)
    slug = re.sub(r"-{2,}", "-", slug)
    slug = slug.strip("-._")
    slug = slug.lower()
    if len(slug) > max_len:
        slug = slug[:max_len].rstrip("-._")
    return slug or "worktree"


def get_base_dir(base_arg: str | None) -> Path:
    """Resolve the base directory for storing worktrees.

    Priority: --base flag > WT_BASE env var > ../<repo>-worktrees/
    """
    if base_arg:
        return Path(base_arg).expanduser().resolve()

    env_base = os.environ.get("WT_BASE")
    if env_base:
        return Path(env_base).expanduser().resolve()

    root = get_repo_root()
    name = get_repo_name()
    return (root.parent / f"{name}-worktrees").resolve()


def resolve_open_mode(cli_mode: str | None) -> str:
    """Resolve which open mode to use.

    Priority: CLI flag (--code/--cursor/--inline) > config file > auto-detect
    """
    from .config import get_open_mode

    mode = cli_mode or get_open_mode()

    if mode in ("code", "cursor"):
        if shutil.which(mode):
            return mode
        print(f"Warning: '{mode}' not found on PATH.", file=sys.stderr)
        return "print"

    if mode == "inline":
        return "inline"

    # Auto-detect
    for cmd in ["code", "cursor"]:
        if shutil.which(cmd):
            return cmd
    return "print"


def create_worktree(dir_path: Path, branch: str) -> None:
    """Create a git worktree, handling local/remote/new branches."""
    if remote_branch_exists(branch) and not local_branch_exists(branch):
        code, _, err = run_git(
            ["worktree", "add", "--track", "-B", branch, str(dir_path), f"origin/{branch}"]
        )
    elif local_branch_exists(branch):
        code, _, err = run_git(["worktree", "add", str(dir_path), branch])
    else:
        # Branch doesn't exist — create new branch from current HEAD
        code, _, err = run_git(["worktree", "add", "-b", branch, str(dir_path)])

    if code != 0:
        print(err.strip() or "Error: failed to create worktree.", file=sys.stderr)
        sys.exit(code)


def open_in_editor(path: Path, editor: str) -> None:
    subprocess.run([editor, "-n", str(path)], check=False)


def run_open(args) -> None:
    ensure_git_repo()

    base_dir = get_base_dir(args.base)
    branch = args.branch

    # Check for existing worktree
    existing = find_worktree_for_branch(branch)
    if existing is not None:
        wt_path = existing
        print(f"Worktree for '{branch}' already exists at {wt_path}", file=sys.stderr)
    else:
        slug = sanitize_branch_to_slug(branch)
        wt_path = base_dir / slug
        base_dir.mkdir(parents=True, exist_ok=True)
        create_worktree(wt_path, branch)
        print(f"Created worktree at {wt_path}", file=sys.stderr)

    # --print: output path to stdout (for scripting)
    if args.print_only:
        print(str(wt_path))
        return

    mode = resolve_open_mode(getattr(args, "open_mode", None))

    if mode == "inline":
        # Print path for shell cd integration
        print(str(wt_path))
        return

    if mode in ("code", "cursor"):
        open_in_editor(wt_path, mode)
    else:
        print(str(wt_path))
