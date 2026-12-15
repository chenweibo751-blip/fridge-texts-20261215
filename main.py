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
    # 写出前再过一遍通用校验（非空/长度/控制字符），并固定输出文件权限
    line = validate_entry_text(line)
    target.write_text(line + "\n", encoding="utf-8")
    try:
        target.chmod(0o644)
    except OSError:
        pass  # 某些挂载文件系统不支持 chmod，不因此让条目失败
    os.chmod(target, 0o644)
    print(line)


def validate_entry_text(text):
    """校验条目文案：非空、长度合理、无控制字符，避免输出损坏内容。"""
    if not isinstance(text, str):
        raise TypeError("entry text must be a string")
    cleaned = text.strip()
    if not cleaned:
        raise ValueError("entry text must not be empty")
    if len(cleaned) > 2000:
        raise ValueError("entry text is unexpectedly long")
    bad = [ch for ch in cleaned if ord(ch) < 32 and ch not in "\n\t"]
    if bad:
        raise ValueError("entry text contains control characters")
    # 连续空行压缩为最多一行，保证终端输出整洁
    lines = [line.rstrip() for line in cleaned.splitlines()]
    compact = []
    blank_run = 0
    for line in lines:
        if line.strip():
            blank_run = 0
            compact.append(line)
        else:
            blank_run += 1
            if blank_run <= 1:
                compact.append(line)
    return "\n".join(compact).strip()


if __name__ == "__main__":
    main()
