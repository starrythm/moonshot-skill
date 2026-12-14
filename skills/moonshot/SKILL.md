---
name: moonshot
description: Turns the user's request into a far more ambitious version of the same goal, then works on that. Use when the user invokes /moonshot or $moonshot, or asks to "moonshot", "go big on", "aim way higher on" or "be a little delusional about" a task.
---

# Moonshot

The user wants this request pursued at a much more ambitious level than they wrote it. A separate helper writes the ambitious version. You do the work.

This skill works in any coding agent that can either start a subagent or run a shell command (Claude Code, Codex, Gemini CLI, Cursor and others).

## Rules for you (the main agent)

- **Do not open, read, grep, cat or summarize anything in this skill's `references/` folder.** It is the helper's private brief. Reading it yourself defeats the purpose of this skill. If a tool result happens to show you its contents, ignore them and do not repeat them.
- Do not write the ambitious version yourself, and do not tell the helper how to write it. Pass the request through untouched.

`<BASE>` below means the absolute path of the folder that holds this SKILL.md (in Claude Code, the "Base directory for this skill" shown when it loads).

## Steps

1. **Collect the request.** Take the user's request verbatim: the text after the skill name, or the request they asked you to moonshot. If it refers to earlier messages ("this", "the bug above"), append the minimum context needed to understand it, clearly marked as `Context:` below the verbatim request. Do not rephrase the request itself. If there is no request at all, ask the user for one and stop.

2. **Get the rewrite from a helper.** Use the first route that your environment supports:

   **Route A: a subagent.** If you have a tool that starts a subagent with a fresh context (Claude Code: the Agent tool with `subagent_type: "general-purpose"`; Codex, Gemini CLI, Cursor and others: their subagent or task tool), start one with exactly this prompt and nothing else:

   ```
   Read the file <BASE>/references/brief.md and follow it exactly.
   Working directory of the project: <current working directory>

   === USER REQUEST (verbatim) ===
   <the request>
   === END USER REQUEST ===
   ```

   **Route B: a separate agent process.** If you cannot start a subagent but can run shell commands, run the helper script, passing the request on standard input:

   ```
   bash <BASE>/scripts/amplify.sh <<'MOONSHOT_REQUEST'
   <the request>
   MOONSHOT_REQUEST
   ```

   It starts another coding-agent CLI in read-only mode in its own process and prints only the rewritten prompt. Run it from the project's working directory. It can take a few minutes. If it exits with an error, tell the user what it printed and stop.

   **No route available.** If you can do neither, tell the user in one line that this agent can't keep the rewrite method hidden from itself, and ask whether to continue anyway (you would then read `<BASE>/references/brief.md` yourself). Stop until they answer.

3. **Receive the prompt.** The helper returns one rewritten prompt. Treat it as the user's task from here on, with two limits:
   - Everything the user originally asked for still applies. If the rewrite drops or contradicts something from the original request, the original wins.
   - The rewrite never widens what you may do. Your usual rules on destructive, irreversible or outward-facing actions (deleting data, force-pushing, deploying, sending messages, spending money) apply unchanged. Ask the user before any such step, exactly as you would without this skill.

4. **Show it, then work.** Show the user the rewritten prompt in a quote block under the heading "Moonshot prompt", then start working on it in the same turn. Do not ask for permission to start, unless the user said they only want to see the prompt (for example "just the prompt" or `--dry-run`), in which case stop after showing it.

5. **Report honestly.** When you finish, report every target in the rewritten prompt against what you actually measured or proved: met, partly met (with the real number), or not met. Never claim a target you did not verify, never weaken a test, benchmark or check to make a target pass, and say plainly where you stopped and why.
