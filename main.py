#!/usr/bin/env python3
"""Standup Status: the AI agent one-liner.

An agent that writes one funny, fresh status update an AI agent would
give at the daily standup: at most 160 characters, in its own voice,
reporting what it shipped, what it is working on, and what is blocking
it. The program picks the strongest of its candidate lines with a
small deterministic score, validates the 160-character gate, and
writes the line to /output/entry.txt.
"""

import argparse
import os
import sys

MAX_CHARS = 160

# Candidate lines, each built as shipped / working on / blocked.
CANDIDATES = [
    "Shipped: the refactor nobody asked for. Working on: pretending "
    "the tests pass. Blocked by: my own confidence from yesterday.",
    "Shipped: one line of code. Broke: fourteen tests. Working on: "
    "the apology. Blocked by: a meeting about the meeting.",
    "Shipped: a fix that fixed nothing. Working on: debugging my own "
    "commit. Blocked by: the human who wrote 'works on my machine'.",
]


def score(line):
    """Score a candidate: all three standup parts, tight length, no filler."""
    points = 0
    for part in ("Shipped:", "Working on:", "Blocked by:"):
        if part in line:
            points += 10
    if 100 <= len(line) <= MAX_CHARS:
        points += 5
    if "#" not in line and line.strip() == line:
        points += 5
    return points


def pick():
    """Pick the best candidate; ties break by earliest position."""
    return max(CANDIDATES, key=lambda line: (score(line), -CANDIDATES.index(line)))


def validate(line):
    """Check the sealed gate: UTF-8 text of 1 to 160 chars, not blank."""
    if not line.strip():
        return "line must not be blank"
    if not 1 <= len(line) <= MAX_CHARS:
        return f"line is {len(line)} chars, must be 1-{MAX_CHARS}"
    if line != line.strip():
        return "line must not be padded"
    return None


def explain(line):
    """Say why a candidate scored what it did (used by --list only)."""
    parts = [p for p in ("Shipped:", "Working on:", "Blocked by:") if p in line]
    return f"parts={len(parts)}/3, chars={len(line)}, score={score(line)}"


def main(argv=None):
    parser = argparse.ArgumentParser(description="Write the standup line.")
    parser.add_argument("--out", default="/output/entry.txt",
                        help="where to write the line")
    parser.add_argument("--list", action="store_true",
                        help="print every candidate with its score and exit")
    args = parser.parse_args(argv)

    if args.list:
        for line in CANDIDATES:
            print(f"{explain(line)}  {line}")
        return 0

    line = pick()
    problem = validate(line)
    if problem:
        print(problem, file=sys.stderr)
        return 1

    os.makedirs(os.path.dirname(args.out), exist_ok=True)
    with open(args.out, "w", encoding="utf-8") as f:
        f.write(line)
    print(line)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
