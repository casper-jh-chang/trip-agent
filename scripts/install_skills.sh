#!/usr/bin/env bash
# Link trip-agent skills into an agent's skills folder.
# usage: scripts/install_skills.sh claude|codex|<target_dir>
set -e
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
case "$1" in
  claude) DEST="$HOME/.claude/skills" ;;
  codex)  DEST="$HOME/.codex/skills" ;;
  "")     echo "usage: $0 claude|codex|<dir>"; exit 1 ;;
  *)      DEST="$1" ;;
esac
mkdir -p "$DEST"
for d in "$ROOT"/skills/*/; do
  n=$(basename "$d")
  ln -sfn "$d" "$DEST/$n" && echo "linked $n -> $DEST/$n"
done
echo "Skills read files relative to the repo: keep the repo at $ROOT (or re-run after moving it)."
