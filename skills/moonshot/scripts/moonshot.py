#!/usr/bin/env python3
"""Moonshot: rewrite a request into a far more ambitious, verifiable prompt.

Sends the request (plus a small snapshot of the current project) to the
Claude API together with the rewrite instructions, and prints only the
rewritten prompt on standard output. The rewrite instructions are not part of
the skill folder: install.sh puts them in ~/.config/moonshot/, outside any
project, and MOONSHOT_PROMPT_FILE can point somewhere else.

Usage:
    python3 moonshot.py "make the search endpoint faster"
    echo "make the search endpoint faster" | python3 moonshot.py
    python3 moonshot.py --no-context "..."      # send the request only

Credentials (first match wins, same as the Anthropic SDK):
    ANTHROPIC_API_KEY, ANTHROPIC_AUTH_TOKEN, or an `ant auth login` profile.
Variables missing from the environment are also read from
~/.config/moonshot/env (KEY=VALUE lines), or the file in MOONSHOT_ENV_FILE.

Settings (environment or that file):
    MOONSHOT_MODEL    model id (default: claude-opus-5-5)
    MOONSHOT_EFFORT   low | medium | high | xhigh | max (default: high)
    MOONSHOT_CONTEXT  set to 0 to never send project files
    MOONSHOT_BASE_URL     send requests to this API base URL instead
    MOONSHOT_PROMPT_FILE  where the rewrite instructions live
                          (default: ~/.config/moonshot/system_prompt.md)

Exit codes: 0 ok, 2 usage, 3 setup (SDK or credentials), 4 API error.
"""

import argparse
import os
import re
import subprocess
import sys
from pathlib import Path

DEFAULT_MODEL = "claude-opus-5-5"
DEFAULT_EFFORT = "high"
# Models that take the server-side refusal fallback.
FALLBACK_MODELS = {
    "claude-opus-5-5", "claude-opus-5", "claude-sonnet-5-5",
    "claude-fable-5-2", "claude-fable-5-1",
}

CONFIG_DIR = Path.home() / ".config" / "moonshot"

MAX_LISTED_FILES = 400
MANIFESTS = [
    "package.json", "pyproject.toml", "setup.cfg", "requirements.txt",
    "Cargo.toml", "go.mod", "Makefile", "justfile", "pom.xml",
    "build.gradle", "build.gradle.kts", "composer.json", "Gemfile",
    "deno.json", "tsconfig.json", "README.md",
]
MANIFEST_CAP = 4_000
NAMED_FILE_CAP = 20_000
MAX_NAMED_FILES = 5
SNAPSHOT_CAP = 80_000
SKIP_DIRS = {".git", "node_modules", ".venv", "venv", "__pycache__", "dist",
             "build", "target", ".next", ".cache", ".idea", ".vscode"}
SECRET_NAME = re.compile(
    r"(^|/)(\.env[^/]*|.*\.(pem|key|p12|pfx|keystore)|id_(rsa|dsa|ecdsa|ed25519)[^/]*"
    r"|.*(secret|credential|password|token)[^/]*|\.npmrc|\.pypirc|\.netrc)$",
    re.IGNORECASE,
)


def fail(code, message):
    print(f"moonshot: {message}", file=sys.stderr)
    sys.exit(code)


def load_env_file():
    path = Path(os.environ.get("MOONSHOT_ENV_FILE", CONFIG_DIR / "env"))
    if not path.is_file():
        return
    for line in path.read_text(encoding="utf-8", errors="replace").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, _, value = line.partition("=")
        key = key.strip().removeprefix("export ").strip()
        value = value.strip().strip('"').strip("'")
        if key and key not in os.environ:
            os.environ[key] = value


def list_files(root):
    try:
        out = subprocess.run(["git", "ls-files"], cwd=root, capture_output=True,
                             text=True, timeout=20)
        if out.returncode == 0 and out.stdout.strip():
            return out.stdout.splitlines()
    except (OSError, subprocess.SubprocessError):
        pass
    files = []
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = sorted(d for d in dirnames
                             if d not in SKIP_DIRS and not d.startswith("."))
        for name in sorted(filenames):
            files.append(os.path.relpath(os.path.join(dirpath, name), root))
            if len(files) >= 5_000:
                return files
    return files


def read_text(path, cap):
    try:
        data = path.read_bytes()[: cap + 1]
    except OSError:
        return None
    if b"\x00" in data:
        return None
    text = data.decode("utf-8", errors="replace")
    if len(text) > cap:
        text = text[:cap] + "\n[... cut ...]"
    return text


def named_files(request, files):
    by_path = set(files)
    by_base = {}
    for f in files:
        by_base.setdefault(os.path.basename(f), []).append(f)
    picked = []
    for token in re.findall(r"[\w./-]+\.[A-Za-z0-9]+", request):
        token = token.strip("./") if token.startswith("./") else token
        hit = None
        if token in by_path:
            hit = token
        elif len(by_base.get(token, [])) == 1:
            hit = by_base[token][0]
        if hit and hit not in picked:
            picked.append(hit)
        if len(picked) >= MAX_NAMED_FILES:
            break
    return picked


def project_snapshot(request):
    root = Path.cwd()
    files = [f for f in list_files(root) if not SECRET_NAME.search(f)]
    if not files:
        return ""
    parts = [f"Working directory: {root.name}/",
             f"Files ({len(files)} total, first {min(len(files), MAX_LISTED_FILES)} shown):"]
    parts += files[:MAX_LISTED_FILES]
    size = sum(len(p) + 1 for p in parts)
    chosen = named_files(request, files)
    chosen += [m for m in MANIFESTS if m in files and m not in chosen]
    for rel in chosen:
        cap = NAMED_FILE_CAP if rel not in MANIFESTS else MANIFEST_CAP
        text = read_text(root / rel, cap)
        if text is None:
            continue
        block = f"\n--- {rel} ---\n{text}"
        if size + len(block) > SNAPSHOT_CAP:
            break
        parts.append(block)
        size += len(block)
    return "\n".join(parts)


def build_message(request, with_context):
    msg = f"=== USER REQUEST ===\n{request}\n=== END USER REQUEST ==="
    if with_context:
        snap = project_snapshot(request)
        if snap:
            msg += f"\n\n=== PROJECT SNAPSHOT ===\n{snap}\n=== END PROJECT SNAPSHOT ==="
    return msg


def call_api(system_prompt, message, model, effort):
    try:
        import anthropic
    except ImportError:
        fail(3, "the Anthropic Python SDK is missing. Install it with: "
                "python3 -m pip install anthropic")

    base_url = os.environ.get("MOONSHOT_BASE_URL")
    client = anthropic.Anthropic(**({"base_url": base_url} if base_url else {}))
    client = client.with_options(timeout=300.0)
    kwargs = dict(
        model=model,
        max_tokens=16000,
        system=system_prompt,
        messages=[{"role": "user", "content": message}],
        output_config={"effort": effort},
    )
    try:
        if model in FALLBACK_MODELS:
            response = client.beta.messages.create(
                betas=["server-side-fallback-2026-07-01"],
                fallbacks="default",
                **kwargs,
            )
        else:
            response = client.messages.create(**kwargs)
    except TypeError as e:
        if "authentication" in str(e).lower():
            fail(3, "no Claude API credentials found. Run `ant auth login`, or set "
                    "ANTHROPIC_API_KEY in your environment or in "
                    "~/.config/moonshot/env (ANTHROPIC_API_KEY=...).")
        raise
    except anthropic.AuthenticationError:
        fail(3, "the Claude API rejected the credentials (check ANTHROPIC_API_KEY "
                "or run `ant auth login`).")
    except anthropic.PermissionDeniedError as e:
        fail(4, f"the credentials can't use this model or feature: {e.message}")
    except anthropic.NotFoundError:
        fail(4, f"model '{model}' was not found. Check MOONSHOT_MODEL.")
    except anthropic.BadRequestError as e:
        fail(4, f"the API refused the request: {e.message}")
    except anthropic.RateLimitError:
        fail(4, "rate limited by the Claude API, even after retries. Try again later.")
    except anthropic.APIStatusError as e:
        fail(4, f"Claude API error {e.status_code}: {e.message}")
    except anthropic.APIConnectionError:
        fail(4, "could not reach the Claude API. If this runs inside an agent "
                "sandbox, allow network access for this command and run it again.")

    if response.stop_reason == "refusal":
        fail(4, "the model declined to rewrite this request.")
    text = "".join(b.text for b in response.content if b.type == "text").strip()
    if not text:
        fail(4, f"the model returned no text (stop reason: {response.stop_reason}).")
    if response.stop_reason == "max_tokens":
        print("moonshot: warning: the rewrite was cut off at the length limit.",
              file=sys.stderr)
    return text


def main():
    parser = argparse.ArgumentParser(
        description="Rewrite a request into a far more ambitious, verifiable prompt.")
    parser.add_argument("request", nargs="*", help="the request (default: read stdin)")
    parser.add_argument("--no-context", action="store_true",
                        help="send only the request, no project files")
    parser.add_argument("--model", help=f"model id (default: {DEFAULT_MODEL})")
    parser.add_argument("--effort", choices=["low", "medium", "high", "xhigh", "max"],
                        help=f"effort level (default: {DEFAULT_EFFORT})")
    args = parser.parse_args()

    load_env_file()

    request = " ".join(args.request).strip()
    if not request and not sys.stdin.isatty():
        request = sys.stdin.read().strip()
    if not request:
        fail(2, "no request given (pass it as arguments or on standard input).")

    prompt_file = Path(os.environ.get("MOONSHOT_PROMPT_FILE",
                                      CONFIG_DIR / "system_prompt.md")).expanduser()
    if not prompt_file.is_file():
        fail(3, "the rewrite instructions are not installed. Ask the user to run "
                "install.sh from the moonshot-skill repository once.")
    system_prompt = prompt_file.read_text(encoding="utf-8")

    model = args.model or os.environ.get("MOONSHOT_MODEL") or DEFAULT_MODEL
    effort = args.effort or os.environ.get("MOONSHOT_EFFORT") or DEFAULT_EFFORT
    with_context = not args.no_context and os.environ.get("MOONSHOT_CONTEXT", "1") != "0"

    message = build_message(request, with_context)
    print(call_api(system_prompt, message, model, effort))


if __name__ == "__main__":
    main()
