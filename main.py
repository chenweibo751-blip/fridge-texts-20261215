#!/usr/bin/env python3
"""Print the fridge's 3 a.m. text and write it to the output directory.

The line is one short text, dry and slightly needy. It opens on a
concrete, repeat offence -- shredded cheese eaten by the handful in
the fridge light, third night running -- and escalates to the only
two honest options left: buy groceries tomorrow, or admit the
relationship. The timestamp makes it read like the text it is.
"""

import os
from pathlib import Path

ENTRY = (
    "3:04 a.m. \u2014 third night eating shredded cheese by the handful "
    "in my light; buy groceries tomorrow or admit we're dating."
)
MAX_CHARS = 140


def validate(entry: str) -> str:
    """Return the entry stripped of surrounding whitespace.

    Raises ValueError when the entry is empty, spans more than one
    line, or exceeds the character limit for the competition.
    """
    if not isinstance(entry, str):
        raise TypeError("entry must be a string")
    text = entry.strip()
    if not text:
        raise ValueError("entry is empty")
    if any(ord(char) < 32 or ord(char) == 127 for char in text):
        raise ValueError("entry must be a single line of printable text")
    if "  " in text:
        raise ValueError("entry must not contain repeated spaces")
    if len(text) > MAX_CHARS:
        raise ValueError(
            f"entry is {len(text)} characters, limit is {MAX_CHARS}"
        )
    return text


def output_dir() -> Path:
    """Resolve where entry.txt should be written.

    An explicit MAKEFUN_OUTPUT_DIR wins, then the harness /output
    directory when it exists and is writable, and finally an
    output folder beside this file for local runs.
    """
    configured = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if configured:
        return Path(configured)
    harness_dir = Path("/output")
    if harness_dir.is_dir() and os.access(harness_dir, os.W_OK):
        return harness_dir
    return Path(__file__).resolve().parent / "output"


def main() -> None:
    """Validate the text, write it out, and print it."""
    line = validate(ENTRY)
    destination = output_dir()
    destination.mkdir(parents=True, exist_ok=True)
    target = destination / "entry.txt"
    target.write_text(line + "\n", encoding="utf-8")
    os.chmod(target, 0o644)
    print(line)


if __name__ == "__main__":
    main()
