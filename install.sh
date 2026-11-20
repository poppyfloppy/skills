#!/usr/bin/env bash
# Ставит скиллы ссылками для агентов, которые читают ~/.agents/skills/ (по их документации — Codex, Gemini CLI, Copilot CLI; не проверено).
# Claude Code ставит репозиторий как плагин — см. README.
set -euo pipefail
shopt -s nullglob

REPO="$(cd "$(dirname "$0")" && pwd)"
TARGET="${AGENTS_SKILLS_DIR:-$HOME/.agents/skills}"

link_skill() {
  local source="${1%/}"
  local link="$TARGET/$(basename "$source")"
  if [[ -e "$link" && ! -L "$link" ]]; then
    echo "пропущено: $link — не ссылка, не трогаю"
    return
  fi
  if [[ -L "$link" && "$(readlink "$link")" != "$source" ]]; then
    echo "пропущено: $link — ссылка на $(readlink "$link"), не трогаю"
    return
  fi
  ln -sfn "$source" "$link"
  echo "готово: $link → $source"
}

mkdir -p "$TARGET"
for skill in "$REPO"/skills/*/; do
  link_skill "$skill"
done

cat <<NOTE

Правила и профиль платформы агент должен видеть в каждой сессии.
Добавьте в его глобальные инструкции (например, ~/.codex/AGENTS.md) содержимое:
  $REPO/rules/*.md
  $REPO/platforms/generic.yaml  (или свой профиль platforms/<агент>.yaml)
NOTE
