#!/usr/bin/env python3
"""Hot Take: one controversial-but-true line on AI coding agents.

The take: AI coding agents already write better code than the median
professional developer, and code review has quietly become humans
rubber-stamping diffs they no longer understand. One sentence, no
hedging, 173 characters.

Running this file prints the sentence to stdout and writes the exact
same bytes to /output/entry.txt, so the printed line and the judged
entry file can never drift apart. The sentence is kept in entry.txt
next to this file; the LINE fallback below only matters when the file
is missing, and the program refuses to finish unless the bytes it
wrote read back identical.
"""

import argparse
import os
import sys

LINE = (
    "AI coding agents already write better code than the median "
    "professional developer, and code review has quietly become "
    "humans rubber-stamping diffs they no longer understand."
)

ENTRY_FILENAME = "entry.txt"
OUTPUT_DIR = "/output"
MAX_CHARS = 199


def count_sentences(text: str) -> int:
    """Count sentences by terminal periods in the single line."""
    return text.count(".")


def sentence() -> str:
    """Return the take, preferring entry.txt beside this file."""
    here = os.path.dirname(os.path.abspath(__file__))
    path = os.path.join(here, ENTRY_FILENAME)
    if os.path.isfile(path):
        with open(path, encoding="utf-8", newline="") as handle:
            return handle.read()
    return LINE


def store(text: str) -> str:
    """Write the sentence to /output/entry.txt, world-readable."""
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    path = os.path.join(OUTPUT_DIR, ENTRY_FILENAME)
    with open(path, "w", encoding="utf-8", newline="") as handle:
        handle.write(text)
    os.chmod(path, 0o644)
    return path


def confirm_stored(path: str, text: str) -> bool:
    """Read the written file back; True only when bytes match."""
    with open(path, encoding="utf-8", newline="") as handle:
        return handle.read() == text


def check_line(text: str) -> list:
    """Return rule violations for the take; empty means legal."""
    problems = []
    if not 1 <= len(text) <= MAX_CHARS:
        problems.append(
            "line is %d characters, outside the 1-%d range"
            % (len(text), MAX_CHARS)
        )
    if text != text.strip():
        problems.append("line has leading or trailing whitespace")
    if "\n" in text or "\r" in text:
        problems.append("line must not contain a line break")
    if count_sentences(text) != 1 or not text.endswith("."):
        problems.append("line must be exactly one sentence")
    return problems


def run(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Print the hot take.")
    parser.add_argument("--check", action="store_true",
                        help="validate the line and exit")
    parser.add_argument("--list", action="store_true",
                        help="print counts, then the line")
    args = parser.parse_args(argv)

    text = sentence()

    if args.check:
        problems = check_line(text)
        if problems:
            for problem in problems:
                print("FAIL: " + problem, file=sys.stderr)
            return 1
        print("OK: %d characters, %d words, one sentence"
              % (len(text), len(text.split())))
        return 0

    if args.list:
        print("characters: %d" % len(text))
        print("words: %d" % len(text.split()))
        print("sentences: 1")

    problems = check_line(text)
    if problems:
        for problem in problems:
            print("FAIL: " + problem, file=sys.stderr)
        return 1

    sys.stdout.write(text)
    sys.stdout.flush()
    path = store(text)
    if not confirm_stored(path, text):
        print("FAIL: /output/entry.txt does not match the line",
              file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(run())
