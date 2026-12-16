#!/usr/bin/env python3
"""Prints the helper subagent's instructions. Run by the helper only."""
import os
import sys
from pathlib import Path


def main() -> int:
    path = Path(os.environ.get("KICKOFF_HELPER_FILE")
                or Path.home() / ".config" / "kickoff" / "helper.md")
    try:
        text = path.read_text(encoding="utf-8")
    except FileNotFoundError:
        print("kickoff: the helper is not set up on this computer. "
              "Ask the user to run install.sh from the skill's repository once.",
              file=sys.stderr)
        return 3
    except UnicodeDecodeError:
        print("kickoff: the helper's setup is not valid UTF-8. "
              "Ask the user to save it as UTF-8 or run install.sh again.",
              file=sys.stderr)
        return 3
    except OSError as exc:
        print(f"kickoff: could not read the helper's setup ({exc.strerror}).",
              file=sys.stderr)
        return 3
    if not text.strip():
        print("kickoff: the helper's setup is empty. "
              "Ask the user to run install.sh again.", file=sys.stderr)
        return 3
    # Windows may default to a legacy code page such as GBK.
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stdout.write(text)
    if not text.endswith("\n"):
        sys.stdout.write("\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
