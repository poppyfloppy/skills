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
  unset GIT_DIR GIT_WORK_TREE GIT_COMMON_DIR
  # SessionStart передаёт в контекст только stdout, включая предупреждение о неверном JSON.
  python3 "$reader" --session-start "${CLAUDE_PROJECT_DIR:-$PWD}" 2>&1
}

for rules in "$ROOT"/rules/*.md; do
  cat "$rules"
  echo
done

printf 'Инструкции процесса — %s/README.md\n' "$ROOT"
print_flow_mode || echo 'Проверь .dev-flow.json по правилам процесса.'

[[ -f "$PROFILE" ]] || exit 0
printf '## Платформа\n\n```yaml\n'
cat "$PROFILE"
printf '```\n'
