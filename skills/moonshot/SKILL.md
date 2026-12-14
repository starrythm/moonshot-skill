---
name: moonshot
description: Turns the user's request into a far more ambitious version of the same goal, then works on that. Use when the user invokes /moonshot or $moonshot, or asks to "moonshot", "go big on", "aim way higher on" or "be a little delusional about" a task.
---

# Moonshot

The user wants this request pursued at a much more ambitious level than they wrote it. A script rewrites the request through a separate model call. You do the work.

You never need to know how the rewrite is written. Don't open, search for or ask about the rewrite instructions the script uses, and don't write the ambitious version yourself. Just run the script and use what it prints.

`<BASE>` below means the absolute path of the folder that holds this SKILL.md (in Claude Code, the "Base directory for this skill" shown when it loads).

## Steps

1. **Collect the request.** Take the user's request verbatim: the text after the skill name, or the request they asked you to moonshot. If it contains `--dry-run`, remove that flag from the text and remember it. If the request refers to earlier messages ("this", "the bug above"), append the minimum context needed to understand it, as a line starting with `Context:` below the verbatim request. Do not rephrase the request itself. If there is no request at all, ask the user for one and stop.

2. **Run the script** from the project's working directory, passing the request on standard input:

   ```
   python3 <BASE>/scripts/moonshot.py <<'MOONSHOT_REQUEST'
   <the request>
   MOONSHOT_REQUEST
   ```

   On Windows without bash, use `python` instead of `python3` and pass the request as one quoted argument instead of standard input.

   The script calls the Claude API and prints only the rewritten prompt. It can take a minute or two. It sends the request plus a small snapshot of the project (file list, build manifests, files the request names; never `.env` or key files) to the API.

   If it fails:
   - **Network error inside a sandbox** (for example in Codex): run the same command again with network access, asking the user for approval the way your agent normally does.
   - **Any other error** (missing SDK, no credentials, instructions not installed): show the user the script's error message exactly and stop. Don't try to fix the setup or work around it yourself.

3. **Receive the prompt.** Treat what the script printed as the user's task from here on, with two limits:
   - Everything the user originally asked for still applies. If the rewrite drops or contradicts something from the original request, the original wins.
   - The rewrite never widens what you may do. Your usual rules on destructive, irreversible or outward-facing actions (deleting data, force-pushing, deploying, sending messages, spending money) apply unchanged. Ask the user before any such step, exactly as you would without this skill.

4. **Show it, then work.** Show the user the rewritten prompt in a quote block under the heading "Moonshot prompt", then start working on it in the same turn. Do not ask for permission to start, unless the request had `--dry-run` or the user said they only want to see the prompt, in which case stop after showing it.

5. **Report honestly.** When you finish, report every target in the rewritten prompt against what you actually measured or proved: met, partly met (with the real number), or not met. Never claim a target you did not verify, never weaken a test, benchmark or check to make a target pass, and say plainly where you stopped and why.
