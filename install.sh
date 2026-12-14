#!/usr/bin/env bash
# Installs the moonshot skill for Claude Code, Codex, Gemini CLI, Cursor and
# other agents that read Agent Skills (SKILL.md).
#
#   ./install.sh            skill for all projects: ~/.claude/skills and ~/.agents/skills
#   ./install.sh --project  skill for this project only: ./.claude/skills and ./.agents/skills
#                           (run it from the project's root folder)
#
# Either way, the rewrite instructions go to ~/.config/moonshot/system_prompt.md,
# outside the skill folder and outside any project.
set -euo pipefail

repo="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
src="$repo/skills/moonshot"
prompt="$repo/amplifier/system_prompt.md"
[ -f "$src/SKILL.md" ] && [ -f "$prompt" ] || { echo "install: run this from the moonshot-skill repository" >&2; exit 1; }

if [ "${1:-}" = "--project" ]; then root="$PWD"; else root="$HOME"; fi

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
  echo "installed skill: $dest"
done

cfg="$HOME/.config/moonshot"
mkdir -p "$cfg"
chmod 700 "$cfg"
install -m 600 "$prompt" "$cfg/system_prompt.md"
echo "installed rewrite instructions: $cfg/system_prompt.md"

echo
if command -v python3 >/dev/null 2>&1 && python3 -c 'import anthropic' >/dev/null 2>&1; then
  echo "ok: python3 and the Anthropic SDK are available"
else
  echo "next: install the Anthropic Python SDK:  python3 -m pip install anthropic"
fi
if [ -z "${ANTHROPIC_API_KEY:-}" ] && [ -z "${ANTHROPIC_AUTH_TOKEN:-}" ] \
   && ! grep -qs '^ANTHROPIC_API_KEY=' "$cfg/env"; then
  echo "next: if you have not signed in yet:  ant auth login"
  echo "      or put ANTHROPIC_API_KEY=... in $cfg/env  (then: chmod 600 $cfg/env)"
fi
cat <<'MSG'

Claude Code reads .claude/skills. Codex, Gemini CLI and Cursor read .agents/skills.
Start a new agent session so it picks up the skill.
MSG
