"""wt shell-init — output shell integration code for cd support."""

from __future__ import annotations

import os

BASH_ZSH_FUNC = r"""
# wt shell integration — add to .bashrc / .zshrc:
#   eval "$(wt shell-init)"
wt() {
    if [[ "$1" == "open" ]]; then
        local dir
        dir="$(command wt "$@")"
        local rc=$?
        if [[ $rc -ne 0 ]]; then
            return "${rc:-1}"
        fi
        if [[ -n "$dir" ]] && [[ -d "$dir" ]]; then
            builtin cd "$dir" || return 1
        fi
    else
        command wt "$@"
    fi
}
""".strip()

FISH_FUNC = r"""
# wt shell integration — add to config.fish:
#   wt shell-init | source
function wt
    if test (count $argv) -ge 2; and test "$argv[1]" = "open"
        set -l dir (command wt $argv)
        set -l rc $status
        if test $rc -ne 0
            return $rc
        end
        if test -n "$dir"; and test -d "$dir"
            builtin cd "$dir"
        end
    else
        command wt $argv
    end
end
""".strip()


def detect_shell() -> str:
    shell = os.environ.get("SHELL", "")
    if "fish" in shell:
        return "fish"
    return "bash"


def run_shell_init(args) -> None:
    shell = getattr(args, "shell", None) or detect_shell()
    if shell == "fish":
        print(FISH_FUNC)
    else:
        print(BASH_ZSH_FUNC)
