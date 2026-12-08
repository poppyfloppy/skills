"""Print the project's dev-flow mode for agents and session hooks."""

import argparse
import json
import sys
from pathlib import Path


def reject_non_json_number(token: str) -> None:
    raise ValueError(f"Недопустимое в JSON число: {token}")


def experimental_enabled(project_root: Path) -> bool:
    config = project_root / ".dev-flow.json"
    try:
        settings = json.loads(config.read_text(encoding="utf-8"), parse_constant=reject_non_json_number)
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
    root = parser.parse_args().project_root
    if not root.is_dir():
        parser.error(f"Каталог проекта недоступен: {root}")
    print("experimental=true" if experimental_enabled(root) else "experimental=false")
