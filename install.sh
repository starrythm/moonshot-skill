#!/usr/bin/env bash
# Installs the moonshot skill for Claude Code, Codex, Gemini CLI, Cursor and
# other agents that read Agent Skills (SKILL.md).
#
#   ./install.sh            user-wide: ~/.claude/skills and ~/.agents/skills
#   ./install.sh --project  this project only: ./.claude/skills and ./.agents/skills
#                           (run it from the project's root folder)
set -euo pipefail

src="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)/skills/moonshot"
[ -f "$src/SKILL.md" ] || { echo "install: skills/moonshot not found next to install.sh" >&2; exit 1; }

if [ "${1:-}" = "--project" ]; then
  root="$PWD"
else
  root="$HOME"
fi

for base in "$root/.claude/skills" "$root/.agents/skills"; do
  dest="$base/moonshot"
  if [ -e "$dest" ] && ! grep -q '^name: moonshot$' "$dest/SKILL.md" 2>/dev/null; then
    echo "skip: $dest exists and is not a moonshot skill, left it alone" >&2
    continue
  fi
  mkdir -p "$base"
  rm -rf "$dest.tmp"
  cp -R "$src" "$dest.tmp"
  rm -rf "$dest"
  mv "$dest.tmp" "$dest"
  chmod +x "$dest/scripts/amplify.sh"
  echo "installed: $dest"
done

cat <<'MSG'

Claude Code reads .claude/skills. Codex, Gemini CLI and Cursor read .agents/skills.
Restart the agent (or start a new session) so it picks up the skill.
MSG
