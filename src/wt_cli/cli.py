"""wt — Git worktree manager CLI entry point."""

from __future__ import annotations

import argparse
import sys


def main() -> None:
    parser = argparse.ArgumentParser(
        prog="wt",
        description="Git worktree manager — quickly create, open, and clean up worktrees.",
    )
    subparsers = parser.add_subparsers(dest="command")

    # wt open
    open_p = subparsers.add_parser("open", help="Create or open a worktree for a branch.")
    open_p.add_argument("branch", help="Branch name to create/open a worktree for.")
    open_p.add_argument(
        "--base", "-b",
        help="Base directory for worktrees (overrides WT_BASE env var).",
    )

    mode_group = open_p.add_mutually_exclusive_group()
    mode_group.add_argument(
        "--code", dest="open_mode", action="store_const", const="code",
        help="Open worktree in VS Code.",
    )
    mode_group.add_argument(
        "--cursor", dest="open_mode", action="store_const", const="cursor",
        help="Open worktree in Cursor.",
    )
    mode_group.add_argument(
        "--inline", dest="open_mode", action="store_const", const="inline",
        help="cd into the worktree (requires: eval \"$(wt shell-init)\").",
    )

    open_p.add_argument(
        "--print", dest="print_only", action="store_true",
        help="Print the worktree path instead of opening an editor.",
    )

    # wt prune
    subparsers.add_parser("prune", help="Interactively remove clean worktrees.")

    # wt list
    subparsers.add_parser("list", help="List all worktrees with branch and status.")

    # wt config
    config_p = subparsers.add_parser("config", help="Get or set configuration values.")
    config_sub = config_p.add_subparsers(dest="config_action")
    config_set = config_sub.add_parser("set", help="Set a config value.")
    config_set.add_argument("key", help="Config key (e.g. open.mode).")
    config_set.add_argument("value", help="Config value to set.")
    config_get = config_sub.add_parser("get", help="Get a config value.")
    config_get.add_argument("key", help="Config key (e.g. open.mode).")

    # wt shell-init
    si_p = subparsers.add_parser("shell-init", help="Output shell integration code for cd support.")
    si_p.add_argument(
        "--shell", choices=["bash", "zsh", "fish"],
        help="Shell type (auto-detected if omitted).",
    )

    args = parser.parse_args()

    if args.command is None:
        parser.print_help()
        sys.exit(1)

    if args.command == "open":
        from .open import run_open
        run_open(args)
    elif args.command == "prune":
        from .prune import run_prune
        run_prune(args)
    elif args.command == "list":
        from .list_cmd import run_list
        run_list(args)
    elif args.command == "config":
        from .config import run_config
        if args.config_action is None:
            config_p.print_help()
            sys.exit(1)
        run_config(args)
    elif args.command == "shell-init":
        from .shell_init import run_shell_init
        run_shell_init(args)
