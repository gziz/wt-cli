"""wt config — read and write persistent configuration."""

from __future__ import annotations

import sys
from pathlib import Path

if sys.version_info >= (3, 11):
    import tomllib
else:
    try:
        import tomllib
    except ModuleNotFoundError:
        import tomli as tomllib  # type: ignore[no-redef]

CONFIG_DIR = Path.home() / ".config" / "wt"
CONFIG_FILE = CONFIG_DIR / "config.toml"

VALID_OPEN_MODES = ("code", "cursor", "inline")


def load_config() -> dict:
    if not CONFIG_FILE.exists():
        return {}
    with open(CONFIG_FILE, "rb") as f:
        return tomllib.load(f)


def save_config(cfg: dict) -> None:
    CONFIG_DIR.mkdir(parents=True, exist_ok=True)
    with open(CONFIG_FILE, "w") as f:
        for section, values in cfg.items():
            f.write(f"[{section}]\n")
            for key, val in values.items():
                f.write(f'{key} = "{val}"\n')
            f.write("\n")


def get_open_mode() -> str | None:
    cfg = load_config()
    return cfg.get("open", {}).get("mode")


def set_open_mode(mode: str) -> None:
    if mode not in VALID_OPEN_MODES:
        print(
            f"Error: invalid mode '{mode}'. Choose from: {', '.join(VALID_OPEN_MODES)}",
            file=sys.stderr,
        )
        sys.exit(1)
    cfg = load_config()
    cfg.setdefault("open", {})["mode"] = mode
    save_config(cfg)
    print(f"Set open.mode = \"{mode}\"")


def run_config(args) -> None:
    if args.config_action == "set":
        key, value = args.key, args.value
        if key == "open.mode":
            set_open_mode(value)
        else:
            print(f"Error: unknown config key '{key}'.", file=sys.stderr)
            sys.exit(1)
    elif args.config_action == "get":
        key = args.key
        if key == "open.mode":
            mode = get_open_mode()
            print(mode if mode else "(not set)")
        else:
            print(f"Error: unknown config key '{key}'.", file=sys.stderr)
            sys.exit(1)
