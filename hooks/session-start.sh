#!/usr/bin/env bash
# Добавляет в каждую сессию Claude Code правила (общение, карта процесса) и профиль платформы.
# Скиллы ссылаются на раздел «Платформа», а не на модели: сменить модель — поправить platforms/claude-code.yaml.
# Отсутствующий файл пропускается, а не роняет хук: иначе пропал бы и остальной контекст.
set -euo pipefail
shopt -s nullglob

ROOT="${CLAUDE_PLUGIN_ROOT:-$(cd "$(dirname "$0")/.." && pwd)}"
PROFILE="$ROOT/platforms/claude-code.yaml"

for rules in "$ROOT"/rules/*.md; do
  cat "$rules"
  echo
done

project_dir="${CLAUDE_PROJECT_DIR:-$(git rev-parse --show-toplevel 2>/dev/null || pwd)}"
mode_reader="$ROOT/scripts/flow-mode.py"
if [[ -f "$project_dir/.dev-flow.json" && -f "$mode_reader" ]] && command -v python3 >/dev/null; then
  python3 "$mode_reader" "$project_dir" || echo 'Проверь .dev-flow.json по правилам процесса.'
fi

[[ -f "$PROFILE" ]] || exit 0
printf '## Платформа\n\nПрофиль платформы для скиллов dev-process, dev-flow, version-handoff и code-style:\n\n```yaml\n'
cat "$PROFILE"
printf '```\n'
