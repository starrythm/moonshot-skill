#!/usr/bin/env bash
# Moonshot helper, Route B: asks a separate, read-only coding-agent process to
# rewrite the request on stdin, and prints only the rewritten prompt.
#
# Picks the first agent CLI it finds: claude, codex, gemini.
# To use another one, set MOONSHOT_CMD to a command that takes a prompt as its
# last argument and prints the reply, e.g.
#   MOONSHOT_CMD='cursor-agent -p --mode ask'
# Set MOONSHOT_AGENT=claude|codex|gemini to force one of the built-in ones.
set -euo pipefail

here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
brief="$(cd "$here/.." && pwd)/references/brief.md"
[ -f "$brief" ] || { echo "moonshot: helper brief not found next to this script" >&2; exit 2; }

request="$(cat)"
if [ -z "${request//[[:space:]]/}" ]; then
  echo "moonshot: no request on standard input" >&2; exit 2
fi

prompt="Read the file $brief and follow it exactly.
Working directory of the project: $PWD

=== USER REQUEST (verbatim) ===
$request
=== END USER REQUEST ==="

if [ -n "${MOONSHOT_CMD:-}" ]; then
  # shellcheck disable=SC2086
  exec $MOONSHOT_CMD "$prompt"
fi

pick="${MOONSHOT_AGENT:-}"
if [ -z "$pick" ]; then
  for c in claude codex gemini; do
    if command -v "$c" >/dev/null 2>&1; then pick="$c"; break; fi
  done
fi

case "$pick" in
  claude)
    # Read-only tools only; prints the final answer.
    exec claude -p --tools "Read,Grep,Glob" --output-format text "$prompt"
    ;;
  codex)
    # Final message goes to stdout, progress to stderr.
    out="$(mktemp)"; trap 'rm -f "$out"' EXIT
    codex exec --sandbox read-only --skip-git-repo-check -o "$out" "$prompt" >/dev/null
    cat "$out"
    ;;
  gemini)
    # Headless run; the brief itself forbids any writes.
    exec gemini -p "$prompt"
    ;;
  "")
    echo "moonshot: no agent CLI found (looked for claude, codex, gemini). Set MOONSHOT_CMD." >&2
    exit 3
    ;;
  *)
    echo "moonshot: unknown MOONSHOT_AGENT '$pick' (use claude, codex or gemini, or set MOONSHOT_CMD)" >&2
    exit 2
    ;;
esac
