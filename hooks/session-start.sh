#!/usr/bin/env bash
# Добавляет в каждую сессию Claude Code правила (общение, карта процесса) и профиль платформы.
# Скиллы ссылаются на раздел «Платформа», а не на модели: сменить модель — поправить platforms/claude-code.yaml.
# Отсутствующий файл пропускается, а не роняет хук: иначе пропал бы и остальной контекст.
set -euo pipefail
shopt -s nullglob

ROOT="${CLAUDE_PLUGIN_ROOT:-$(cd "$(dirname "$0")/.." && pwd)}"
PROFILE="$ROOT/platforms/claude-code.yaml"

print_flow_mode() {
  local reader="$ROOT/scripts/flow-mode.py"
  [[ -f "$reader" ]] || return 1
  command -v python3 >/dev/null || return 1
  # SessionStart передаёт в контекст только stdout, включая предупреждение о неверном JSON.
  python3 "$reader" "$1" 2>&1
}

for rules in "$ROOT"/rules/*.md; do
  cat "$rules"
  echo
done

start_dir="${CLAUDE_PROJECT_DIR:-$PWD}"
project_dir=$(git -C "$start_dir" rev-parse --show-toplevel 2>/dev/null) || project_dir="$start_dir"
if [[ -f "$project_dir/.dev-flow.json" ]]; then
  print_flow_mode "$project_dir" || echo 'Проверь .dev-flow.json по правилам процесса.'
fi

[[ -f "$PROFILE" ]] || exit 0
printf '## Платформа\n\nПрофиль платформы для скиллов dev-process, dev-flow, version-handoff и code-style:\n\n```yaml\n'
cat "$PROFILE"
printf '```\n'
