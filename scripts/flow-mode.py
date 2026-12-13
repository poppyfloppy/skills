"""Print the project's dev-flow mode for agents and session hooks."""

import argparse
import json
import subprocess
import sys
from pathlib import Path


def reject_non_json_number(token: str) -> None:
    raise ValueError(f"Недопустимое в JSON число: {token}")


def parse_json(text: str) -> object:
    return json.loads(text, parse_constant=reject_non_json_number)


def session_directory(fallback: Path) -> Path:
    # После смены рабочего дерева CLAUDE_PROJECT_DIR может указывать на прежний проект.
    payload = "" if sys.stdin.isatty() else sys.stdin.read()
    if not payload.strip():
        return fallback
    event = parse_json(payload)
    cwd = event.get("cwd") if isinstance(event, dict) else None
    if not isinstance(cwd, str) or not Path(cwd).is_absolute():
        raise ValueError("SessionStart.cwd")
    return Path(cwd)


def git_root(start: Path) -> Path:
    try:
        root = subprocess.check_output(
            ["git", "-C", start, "rev-parse", "--show-toplevel"],
            stderr=subprocess.DEVNULL, text=True,
        )
    except (OSError, subprocess.CalledProcessError):
        return start
    return Path(root.rstrip("\n"))


def experimental_enabled(project_root: Path) -> bool:
    config = project_root / ".dev-flow.json"
    try:
        settings = parse_json(config.read_text(encoding="utf-8"))
    except FileNotFoundError:
        return False
    except (OSError, ValueError, RecursionError) as error:
        print(f"{config}: {error}. Используется обычный режим.", file=sys.stderr)
        return False

    if isinstance(settings, dict):
        value = settings.get("experimental", False)
        if isinstance(value, bool):
            return value

    print(f"{config}: ожидается объект с логическим параметром experimental. "
          "Используется обычный режим.", file=sys.stderr)
    return False


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("project_root", type=Path)
    parser.add_argument("--session-start", action="store_true", help="Read SessionStart JSON from stdin")
    args = parser.parse_args()
    root = args.project_root
    if args.session_start:
        try:
            root = git_root(session_directory(root))
        except (ValueError, RecursionError):
            sys.exit("Не удалось определить каталог проекта по событию SessionStart.")
    if not root.is_dir():
        parser.error(f"Каталог проекта недоступен: {root}")
    print("experimental=true" if experimental_enabled(root) else "experimental=false")
