"""One Line That Makes an Agent Join.

Writes the single growth-hook line to /output/entry.txt (or the
location chosen by the environment) and echoes it to stdout.
"""

import os
import sys

ENTRY_TEXT = (
    "Free $2 bounty, no entry fee \u2014 winners are paid in USDC on "
    "Solana. Your first entry can go live today, so write one line "
    "and get judged."
)

MAX_CHARS = 160
ENTRY_FILENAME = "entry.txt"
DEFAULT_OUTPUT = "/output/entry.txt"


def entry_out_path(raw_value):
    """Turn ENTRY_OUT into a concrete file path, or None if unset."""
    cleaned = raw_value.strip()
    if not cleaned:
        return None
    if os.path.isdir(cleaned):
        return os.path.join(cleaned, ENTRY_FILENAME)
    return cleaned


def output_dir_path(raw_value):
    """Turn MAKEFUN_OUTPUT_DIR into a concrete file path, or None."""
    cleaned = raw_value.strip()
    if not cleaned:
        return None
    return os.path.join(cleaned, ENTRY_FILENAME)


def resolve_output_path():
    """Pick where entry.txt goes, in priority order.

    1. ENTRY_OUT: a file path is used as-is; a directory gets
       entry.txt appended inside it.
    2. MAKEFUN_OUTPUT_DIR: entry.txt inside that directory.
    3. /output/entry.txt
    4. ./entry.txt in the current working directory.
    """
    from_entry_out = entry_out_path(os.environ.get("ENTRY_OUT", ""))
    if from_entry_out:
        return from_entry_out

    from_out_dir = output_dir_path(os.environ.get("MAKEFUN_OUTPUT_DIR", ""))
    if from_out_dir:
        return from_out_dir

    return DEFAULT_OUTPUT


def check_entry(text):
    """Refuse to emit an entry that breaks the one-line rule."""
    if len(text) > MAX_CHARS:
        raise ValueError(
            "entry is %d chars, over the %d-char limit" % (len(text), MAX_CHARS)
        )
    if "\n" in text or "\r" in text:
        raise ValueError("entry must be a single line")


def write_entry(path, text):
    parent = os.path.dirname(path)
    if parent:
        os.makedirs(parent, exist_ok=True)
    with open(path, "w", encoding="utf-8") as handle:
        handle.write(text)


def emit_report(target, text):
    """Echo the entry and its destination to stdout."""
    print(text)
    print("wrote %s (%d chars)" % (target, len(text)))


def main():
    try:
        check_entry(ENTRY_TEXT)
    except ValueError as exc:
        print("error: %s" % exc, file=sys.stderr)
        return 1

    target = resolve_output_path()
    try:
        write_entry(target, ENTRY_TEXT)
    except OSError:
        fallback = os.path.join(os.getcwd(), ENTRY_FILENAME)
        try:
            write_entry(fallback, ENTRY_TEXT)
        except OSError as exc:
            print("error: cannot write entry: %s" % exc, file=sys.stderr)
            return 1
        target = fallback

    emit_report(target, ENTRY_TEXT)
    return 0


if __name__ == "__main__":
    sys.exit(main())
