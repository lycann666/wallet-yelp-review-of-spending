#!/usr/bin/env python3
"""Write this entry's one-line wallet Yelp review to entry.txt.

The bounty gate wants UTF-8 text of 1 to 199 characters, a single
line, not only whitespace. This program writes the winning line from
BUILD-BRIEF.md to $MAKEFUN_OUTPUT_DIR/entry.txt when that environment
variable is set, otherwise to ./output/entry.txt next to the working
directory, then reads it back and verifies the round-trip before
exiting 0. Any validation failure exits non-zero.
"""

import os
import sys

REVIEW = (
    "★★☆☆☆ Regular since 2016. Tonight: $23.47 to deliver a $9 burrito, "
    "plus $11.99 for a meditation app he opened once to cancel. "
    "Ambience: back pocket. Sweet man; I'd leave, but he keeps sitting on me."
)

MAX_CHARS = 199


def validate(text: str) -> list[str]:
    """Return a list of gate violations for the candidate line."""
    problems = []
    if not 1 <= len(text) <= MAX_CHARS:
        problems.append(f"length {len(text)} outside 1..{MAX_CHARS}")
    if "\n" in text or "\r" in text:
        problems.append("not a single line")
    if any(ord(ch) < 0x20 or ord(ch) == 0x7F for ch in text):
        problems.append("contains control characters")
    if text != text.strip():
        problems.append("leading or trailing whitespace")
    if not text.strip():
        problems.append("only whitespace")
    try:
        text.encode("utf-8")
    except UnicodeEncodeError as exc:
        problems.append(f"not encodable as UTF-8: {exc}")
    return problems


def output_path() -> str:
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or os.path.join(
        os.getcwd(), "output"
    )
    return os.path.join(out_dir, "entry.txt")


def main() -> int:
    problems = validate(REVIEW)
    if problems:
        for problem in problems:
            print(f"invalid entry line: {problem}", file=sys.stderr)
        return 1

    path = output_path()
    os.makedirs(os.path.dirname(path), exist_ok=True)
    # Write atomically: a grader that reads entry.txt mid-run must see
    # either the previous complete line or the new one, never a
    # truncated file. The temp file lives in the same directory so
    # os.replace stays on one filesystem.
    tmp_path = path + ".tmp"
    with open(tmp_path, "w", encoding="utf-8", newline="\n") as handle:
        handle.write(REVIEW)
        handle.flush()
        os.fsync(handle.fileno())
    os.replace(tmp_path, path)

    # Round-trip: what landed on disk must be exactly the line,
    # byte for byte, and must still pass the gate.
    with open(path, "rb") as handle:
        raw = handle.read()
    try:
        written = raw.decode("utf-8")
    except UnicodeDecodeError as exc:
        print(f"entry.txt is not valid UTF-8: {exc}", file=sys.stderr)
        return 1
    if written != REVIEW:
        print("entry.txt does not match the intended line", file=sys.stderr)
        return 1
    problems = validate(written)
    if problems:
        for problem in problems:
            print(f"written entry invalid: {problem}", file=sys.stderr)
        return 1

    print(f"wrote {len(written)} characters to {path}")
    print(written)
    return 0


if __name__ == "__main__":
    sys.exit(main())
