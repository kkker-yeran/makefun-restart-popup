#!/usr/bin/env python3
"""Output the restart popup entry to /output/entry.txt.

The entry is a single fixed line. Before writing, the program validates
the text (non-empty, single line) and refuses to produce a partial or
corrupted file: on any failure it exits non-zero.
"""

import argparse
import os
import sys

ENTRY = "Restart required: your update is ready, your unsaved work is not, and somehow both are your fault."

DEFAULT_OUTPUT_PATH = "/output/entry.txt"


def validate_entry(text):
    """Check the entry is a single non-empty line with sane UTF-8 size."""
    if not isinstance(text, str) or not text.strip():
        raise ValueError("entry must be a non-empty string")
    if "\n" in text or "\r" in text:
        raise ValueError("entry must be a single line")
    # UTF-8 byte-length validation: the encoded form must round-trip
    # exactly and stay within a sane bound for a one-line entry, so
    # encoding surprises are caught before anything is written.
    encoded = text.encode("utf-8")
    if not encoded or len(encoded) > 4096:
        raise ValueError("entry UTF-8 byte length out of range: %d" % len(encoded))
    if encoded.decode("utf-8") != text:
        raise ValueError("entry does not round-trip through UTF-8")
    return text


def write_entry(path, text):
    """Write the validated entry to the target path with mode 0644.

    After writing, read the file back and compare it byte-for-byte
    with the expected text; any mismatch raises ValueError so a
    truncated or corrupted write is never reported as success.
    """
    directory = os.path.dirname(os.path.abspath(path))
    os.makedirs(directory, exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="") as f:
        f.write(text)
    os.chmod(path, 0o644)
    with open(path, "rb") as f:
        written = f.read()
    if written != text.encode("utf-8"):
        raise ValueError(
            "read-back mismatch: wrote %d bytes, read %d bytes"
            % (len(text.encode("utf-8")), len(written))
        )


def main(argv=None):
    parser = argparse.ArgumentParser(description="Write the entry to a text file.")
    parser.add_argument(
        "--output",
        default=DEFAULT_OUTPUT_PATH,
        help="output path (default: %(default)s)",
    )
    args = parser.parse_args(argv)
    try:
        entry = validate_entry(ENTRY)
        write_entry(args.output, entry)
    except (ValueError, OSError) as exc:
        print("error: failed to produce entry: %s" % exc, file=sys.stderr)
        return 1
    print("wrote %d characters to %s" % (len(entry), args.output))
    return 0


if __name__ == "__main__":
    sys.exit(main())
