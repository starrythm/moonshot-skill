#!/usr/bin/env bash
# Installs the kickoff skill for Claude Code, Codex, Gemini CLI, Antigravity,
# Cursor and other agents that read Agent Skills (SKILL.md).
#
#   ./install.sh            for all projects: ~/.claude/skills, ~/.agents/skills,
#                           and ~/.gemini/config/skills when ~/.gemini exists
#   ./install.sh --project  for this project only: ./.claude/skills and ./.agents/skills
#                           (run it from the project's root folder)
#
# Only skills/kickoff is copied into the skill folders. The helper's
# instructions go to ~/.config/kickoff/helper.md, outside the skill folder and
# outside any project. README.md is never installed.
set -euo pipefail

repo="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
src="$repo/skills/kickoff"
helper="$repo/helper/instructions.md"
[ -f "$src/SKILL.md" ] && [ -f "$helper" ] || { echo "install: run this from the skill's repository" >&2; exit 1; }

usage() { echo "usage: install.sh [--project]   (no option: install for all projects)"; }

project=0
root="$HOME"
if [ "$#" -gt 1 ]; then usage >&2; exit 2; fi
case "${1-}" in
  "") ;;
  --project) project=1; root="$PWD" ;;
  -h|--help) usage; exit 0 ;;
  *) echo "install: unknown option: $1" >&2; usage >&2; exit 2 ;;
esac

bases=("$root/.claude/skills" "$root/.agents/skills")
if [ "$project" = 0 ] && [ -d "$HOME/.gemini" ]; then
  bases+=("$HOME/.gemini/config/skills")
fi

for base in "${bases[@]}"; do
  # Remove the earlier "moonshot" version of this skill, so the old name and
  # description stop showing up in agents.
  old="$base/moonshot"
  if [ -d "$old" ] && grep -q '^name: moonshot$' "$old/SKILL.md" 2>/dev/null; then
    rm -rf "$old"
    echo "removed old version: $old"
  fi

  dest="$base/kickoff"
  if [ -e "$dest" ] && ! grep -q '^name: kickoff$' "$dest/SKILL.md" 2>/dev/null; then
    echo "skip: $dest exists and is not this skill, left it alone" >&2
    continue
  fi
  mkdir -p "$base"
  rm -rf "$dest.tmp"
  cp -R "$src" "$dest.tmp"
  find "$dest.tmp" \( -name '__pycache__' -o -name '*.pyc' \) -prune -exec rm -rf {} +
  rm -rf "$dest"
  mv "$dest.tmp" "$dest"
  echo "installed skill: $dest"
done

cfg="$HOME/.config/kickoff"
mkdir -p "$cfg"
chmod 700 "$cfg"
# Keep a copy of an existing file that differs, in case the user edited it.
if [ -f "$cfg/helper.md" ] && ! cmp -s "$helper" "$cfg/helper.md"; then
  backup="$(mktemp "$cfg/helper.md.bak.$(date +%Y%m%d-%H%M%S).XXXXXX")"
  cp "$cfg/helper.md" "$backup"
  echo "existing helper.md differs, saved a copy: $backup"
fi
install -m 600 "$helper" "$cfg/helper.md"
echo "installed helper setup: $cfg/helper.md"

# Left over from earlier versions.
oldcfg="$HOME/.config/moonshot"
for f in system_prompt.md rules.md; do
  if [ -f "$oldcfg/$f" ]; then rm -f "$oldcfg/$f"; echo "removed old file: $oldcfg/$f"; fi
done
if [ -f "$oldcfg/env" ]; then
  echo "note: $oldcfg/env is no longer used. It may hold an API key; delete it if you don't need it."
fi
rmdir "$oldcfg" 2>/dev/null || true

echo
if command -v python3 >/dev/null 2>&1 || command -v python >/dev/null 2>&1; then
  echo "ok: python is available"
else
  echo "next: install Python 3, the helper subagent uses it"
fi
cat <<'MSG'

Claude Code reads .claude/skills. Codex, Gemini CLI, Antigravity and Cursor read .agents/skills.
The skill needs an agent that can start its own subagent.
Start a new agent session so it picks up the skill.
This repository folder is no longer needed; you can delete it.
MSG
