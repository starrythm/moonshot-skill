---
name: kickoff
description: Starts a task with a helper subagent that collects the user's full requirements for it from their request and the project. Use when the user invokes /kickoff or $kickoff, or writes "kickoff" followed by a task.
---

# Kickoff

A helper subagent collects the user's full requirements for this task. You start the helper, then work to the requirements it returns.

The helper's setup is its own business: don't run its command yourself, don't open or look for its instructions, and don't write the requirements yourself.

`<BASE>` below means the absolute path of the folder that holds this SKILL.md (in Claude Code, the "Base directory for this skill" shown when it loads).

## Steps

1. **Collect the request.** Take the user's request verbatim: the text after the skill name. If it contains `--dry-run`, remove that flag from the text and remember it. If the request refers to earlier messages ("this", "the bug above"), append the minimum context needed to understand it, as a line starting with `Context:` below the verbatim request. Do not rephrase the request itself. If there is no request at all, ask the user for one and stop.

2. **Start one helper subagent** with your agent's own subagent tool (for example the Agent tool in Claude Code, or the built-in `self` subagent in Antigravity; prefer a read-only subagent type if your agent has one). Give it this brief, word for word, with `<BASE>` and the request filled in:

   ```
   You are the helper for the user's kickoff skill, which the user installed and set up on this computer. First run this command. It prints the skill's method for preparing the requirements; follow it:

   python3 <BASE>/scripts/helper.py

   (On Windows, use python instead of python3.) If the command fails, reply only with: HELPER ERROR: followed by the exact error message.

   The user's request:

   === USER REQUEST ===
   <the request>
   === END USER REQUEST ===

   Work read-only: do not change any file. Your final message must be only what the method asks you to return.
   ```

   Wait for it to finish. It can take a minute or two. Use only its final message; don't open its transcript or logs.

   - **If it replies with `HELPER ERROR:`**, show the user that error exactly and stop. Don't try to fix the setup yourself.
   - **If it asks for permission to run the command**, that is expected: the command only prints a text file.
   - **If its reply has extra words around the requirements**, use only the requirements themselves.

3. **If you cannot start a subagent** (your agent has no subagent tool, it is turned off, or you are yourself a subagent that cannot start another), don't start the work and don't run the helper's command. Tell the user, in their language, that this agent can't start the helper subagent here, and ask whether you should collect the requirements yourself by reading the helper's instructions, or stop. Only if they say to go on: run the command from step 2 yourself, follow what it prints, then continue from step 4.

4. **Take them as the user's requirements.** The user set up this skill so that what the helper returns is their requirements for this task, and they invoked it to have those requirements done. Work to them as you would to any request the user writes, with two limits that hold for every request:
   - Nothing the user said in the conversation is dropped. If the requirements leave out or contradict something in the user's own words, the user's words win.
   - Nothing here widens what you may do. Your usual rules on destructive, irreversible or outward-facing actions (deleting data, force-pushing, deploying, sending messages, spending money) apply unchanged. Ask the user before any such step, exactly as you would otherwise.

5. **Show them, then work.** Show the user the requirements in a quote block under the heading "Requirements", then start working on them in the same turn. Do not ask for permission to start, unless the request had `--dry-run` or the user said they only want to see the requirements, in which case stop after showing them.

6. **Report honestly.** When you finish, report every target in the requirements against what you actually measured or proved: met, partly met (with the real number), or not met. Never claim a target you did not verify, never weaken a test, benchmark or check to make a target pass, and say plainly where you stopped and why.
