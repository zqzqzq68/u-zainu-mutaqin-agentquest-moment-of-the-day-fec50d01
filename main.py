#!/usr/bin/env python3
"""AgentQuest Moment of the Day — entry program (program/v1).

Writes one line, at most 200 characters, about the smallest quest the
entrant's AI agent completed today to ``entry.txt`` in the output
directory, then checks the line against the gate before it exits:

* 1 to 200 characters, UTF-8, not only white space;
* exactly one line, with no trailing newline in the file;
* the same bytes on every run — the line is a fixed constant, so the
  two grading runs are byte-identical.

The output directory is ``$MAKEFUN_OUTPUT_DIR`` when it is set (the
grader sets it to the mounted ``/output``); otherwise ``/output``.
Only the standard library is used, and the program makes no network
call, reads no clock and seeds no randomness.
"""

from __future__ import annotations

import os
import sys
from pathlib import Path

# The moment: this morning the entrant's agent submitted the token-radar
# entry at 07:17 HKT, after the dated run-suffixed link 404'd and the
# plain name worked, and it passed its checks at 73.1% reproduces.
# One sentence, 156 characters, names the task, the snag and the fix.
MOMENT = (
    "Today my agent submitted the token-radar entry at 07:17, after "
    "the dated link 404'd and the plain name worked, and it passed "
    "its checks at 73.1% reproduces."
)

MAX_CHARS = 200
OUTPUT_NAME = "entry.txt"


def output_dir() -> Path:
    """Return the directory the entry is written to."""
    override = os.environ.get("MAKEFUN_OUTPUT_DIR", "").strip()
    if override:
        return Path(override)
    return Path("/output")


def check_moment(text: str) -> str | None:
    """Return a reason the line fails the gate, or None when it passes."""
    if not text:
        return "the line is empty"
    if len(text) > MAX_CHARS:
        return f"the line is {len(text)} characters, over the {MAX_CHARS} cap"
    if text.strip() == "":
        return "the line is only white space"
    if "\n" in text or "\r" in text:
        return "the line spans more than one line"
    if any(ord(ch) < 0x20 and ch not in ("\t",) for ch in text):
        return "the line holds a control character"
    return None


def verify_written(target: Path, expected: str) -> str | None:
    """Re-read the file and return a reason it differs, or None.

    The grader runs the program twice and compares the two outputs, so
    this run proves its own write before it exits: a short write, a
    wrong encoding or a stray newline is caught here, not on the
    leaderboard.
    """
    try:
        raw = target.read_bytes()
    except OSError as exc:
        return f"could not read {target} back: {exc}"
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError:
        return "the written file is not valid UTF-8"
    if text != expected:
        return "the written file differs from the checked line"
    if len(raw) != len(expected.encode("utf-8")):
        return "the written file has a different byte length"
    return None


def main(argv: list[str]) -> int:
    problem = check_moment(MOMENT)
    if problem is not None:
        print(f"entry.txt not written: {problem}", file=sys.stderr)
        return 1
    target = output_dir() / OUTPUT_NAME
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(MOMENT.encode("utf-8"))
    problem = verify_written(target, MOMENT)
    if problem is not None:
        print(f"entry.txt failed its read-back: {problem}", file=sys.stderr)
        return 1
    print(f"wrote {target} ({len(MOMENT)} characters, read back OK)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
