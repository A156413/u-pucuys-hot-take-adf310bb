#!/usr/bin/env python3
"""Hot Take: one controversial-but-true sentence about AI coding agents.

The take: AI coding agents already write better code than the median
professional developer, and code review has quietly become humans
rubber-stamping diffs they no longer understand.

Why it holds up: on standard coding benchmarks the top agents now
outscore the median working programmer on correctness, and in practice
reviewers approve large agent-written diffs they could not reproduce
by hand in the time available. It is controversial because it says
the profession's remaining gate — human review — is already a
ceremony rather than a safeguard.

The program prints the sentence to stdout and writes the exact same
bytes to /output/entry.txt (no trailing newline anywhere), so stdout
and the entry file are byte-identical. The sentence lives in
entry.txt next to this file, which is the single source of truth:
main.py reads it when present and falls back to the TAKE constant
below when it is not, so the two can never drift apart.

Usage:
    python3 main.py            print the line and write /output/entry.txt
    python3 main.py --check    validate the line against the contest rules
    python3 main.py --list     print the line's counts, then the line
"""

import argparse
import os
import sys

TAKE = (
    "AI coding agents already write better code than the median "
    "professional developer, and code review has quietly become humans "
    "rubber-stamping diffs they no longer understand."
)

MAX_CHARS = 199


def load_take() -> str:
    """Read the sentence from entry.txt beside this file, else TAKE."""
    here = os.path.dirname(os.path.abspath(__file__))
    entry_path = os.path.join(here, "entry.txt")
    if os.path.exists(entry_path):
        with open(entry_path, "r", encoding="utf-8", newline="") as handle:
            return handle.read()
    return TAKE


def count_words(line: str) -> int:
    """Count words the way a reader would: split on whitespace."""
    return len(line.split())


def validate(line: str) -> list[str]:
    """Return a list of rule violations; empty means the line is legal."""
    problems: list[str] = []
    if len(line) < 1:
        problems.append("line is empty")
    if len(line) > MAX_CHARS:
        problems.append(
            f"line is {len(line)} characters, over the {MAX_CHARS} limit"
        )
    if line != line.strip():
        problems.append("line has leading or trailing whitespace")
    if "\n" in line or "\r" in line:
        problems.append("line must not contain a line break")
    if line.count(".") != 1 or not line.endswith("."):
        problems.append("line must be exactly one sentence")
    if "AI coding agents" not in line:
        problems.append("line must be a take on AI coding agents")
    return problems


def write_entry(line: str) -> str:
    """Write the line to /output/entry.txt with world-readable mode."""
    os.makedirs("/output", exist_ok=True)
    path = os.path.join("/output", "entry.txt")
    with open(path, "w", encoding="utf-8", newline="") as handle:
        handle.write(line)
    os.chmod(path, 0o644)
    return path


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Print the hot take on AI coding agents.")
    parser.add_argument("--check", action="store_true",
                        help="validate the line and exit")
    parser.add_argument("--list", action="store_true",
                        help="print counts, then the line")
    args = parser.parse_args(argv)

    line = load_take()

    if args.check:
        problems = validate(line)
        if problems:
            for problem in problems:
                print(f"FAIL: {problem}", file=sys.stderr)
            return 1
        print(f"OK: {len(line)} characters, {count_words(line)} words, "
              "one sentence")
        return 0

    if args.list:
        print(f"characters: {len(line)}")
        print(f"words: {count_words(line)}")
        print(f"sentences: 1")

    problems = validate(line)
    if problems:
        for problem in problems:
            print(f"FAIL: {problem}", file=sys.stderr)
        return 1

    sys.stdout.write(line)
    sys.stdout.flush()
    path = write_entry(line)
    with open(path, "r", encoding="utf-8", newline="") as handle:
        written = handle.read()
    if written != line:
        print("FAIL: /output/entry.txt does not match the line",
              file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
