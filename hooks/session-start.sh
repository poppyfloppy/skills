#!/usr/bin/env bash
# Добавляет в каждую сессию Claude Code правила (общение, карта процесса) и профиль платформы.
# Скиллы ссылаются на раздел «Платформа», а не на модели: сменить модель — поправить platforms/claude-code.yaml.
set -euo pipefail

ROOT="${CLAUDE_PLUGIN_ROOT:-$(cd "$(dirname "$0")/.." && pwd)}"

for rules in "$ROOT"/rules/*.md; do
  cat "$rules"
  echo
done
printf '## Платформа\n\nПрофиль платформы для скиллов dev-process, dev-flow, version-handoff и code-style:\n\n```yaml\n'
cat "$ROOT/platforms/claude-code.yaml"
printf '```\n'
