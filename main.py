"""Entrypoint for "The Worst Sentence in a Code Review".

The entry (entry.txt, one line, 109 characters) is the most passive-
aggressive sentence a reviewer could leave on a pull request: the
reviewer rewrote the whole PR over lunch, kept the logic, renamed the
variables, and merged before the author could object. It is a single
line because the bounty asks for one line, at most 280 characters.

This script does one thing: copy entry.txt byte for byte to
/output/entry.txt, after a validation gate checks the entry is
exactly one line, 1-280 characters, with no invisible characters.
If the gate fails it raises ValueError and writes nothing, so a bad
entry can never be submitted silently.

Stdlib only (os). No network, no third-party imports, and no reads
outside this entry directory, so it runs cleanly in the sandbox.
"""

import os

# Invisible characters that must never sneak into a one-line entry:
# zero-width space, zero-width non-joiner, zero-width joiner, and
# the byte-order mark (which can hide at the start of a file).
_INVISIBLE = ("\u200b", "\u200c", "\u200d", "\ufeff")


def _validate(data):
    """Check the raw entry bytes; raise ValueError on any violation.

    Rules: exactly one line (one trailing newline allowed, no other
    line breaks), 1-280 characters of text, and no invisible or
    control characters anywhere in the text.

    The invisible-character rule matters because zero-width
    characters and a stray byte-order mark are invisible in a
    rendered line but still count toward the 280-character budget
    and can smuggle hidden content past a human reader. Rejecting
    them here keeps the submitted line exactly what it looks like.
    """
    text = data.decode("utf-8")
    if text.endswith("\n"):
        text = text[:-1]
    if "\n" in text or "\r" in text:
        raise ValueError("entry must be exactly one line")
    if not 1 <= len(text) <= 280:
        raise ValueError("entry must be 1-280 characters")
    for ch in text:
        if ch in _INVISIBLE or ord(ch) < 32 or ord(ch) == 127:
            raise ValueError("entry contains an invisible character")
    return data


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    with open(os.path.join(here, "entry.txt"), "rb") as f:
        data = f.read()
    _validate(data)
    os.makedirs("/output", exist_ok=True)
    with open("/output/entry.txt", "wb") as f:
        f.write(data)


if __name__ == "__main__":
    main()
