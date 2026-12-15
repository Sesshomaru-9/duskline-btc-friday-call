#!/usr/bin/env python3
"""Duskline BTC Friday Call — make.fun entry.

Writes one dated Bitcoin price call (at most 160 characters) to
$MAKEFUN_OUTPUT_DIR/entry.txt and nowhere else. Standard library only,
deterministic, no network access. The entry text is a fixed constant:
the program never reads anything from outside itself.
"""

import os
import re
import sys

ENTRY_TEXT = (
    "BTC closes Friday, Dec 18 at $46,350: today's dip was bought hard, "
    "but sellers cap every bounce below the prior close, so the "
    "recovery stalls there."
)

MAX_CHARS = 160


def _validate_entry(text: str) -> None:
    """Assert the entry text satisfies the competition gate.

    The gate requires UTF-8 text of 1 to 160 characters, not only
    white space. The brief additionally asks for one exact dollar
    figure and one reason, on a single line.
    """
    assert isinstance(text, str), "entry text must be a string"
    assert text, "entry text must not be empty"
    assert text.strip(), "entry text must not be only white space"
    assert text == text.strip(), "entry must not have outer whitespace"
    assert "\n" not in text and "\r" not in text, "entry must be one line"
    assert len(text) <= MAX_CHARS, (
        f"entry is {len(text)} chars, over the {MAX_CHARS} limit"
    )
    text.encode("utf-8")  # must be valid UTF-8
    figures = re.findall(r"\$[0-9][0-9,]*", text)
    assert len(figures) == 1, f"entry must carry one dollar figure: {figures}"
    assert re.fullmatch(r"\$[0-9]{2},[0-9]{3}", figures[0]), figures
    assert "Friday, Dec 18" in text, "entry must date the call"
    reason = text.split(":", 1)[1].strip() if ":" in text else ""
    assert len(reason) >= 40, "entry must carry one substantive reason"


def _output_path() -> str:
    """Resolve $MAKEFUN_OUTPUT_DIR/entry.txt, refusing repo-local writes."""
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if not out_dir:
        raise RuntimeError("MAKEFUN_OUTPUT_DIR is not set; refusing to guess")
    resolved = os.path.realpath(out_dir)
    repo_dir = os.path.realpath(os.path.dirname(os.path.abspath(__file__)))
    if resolved == repo_dir or resolved.startswith(repo_dir + os.sep):
        raise RuntimeError("output directory must be outside the repository")
    os.makedirs(resolved, exist_ok=True)
    return os.path.join(resolved, "entry.txt")


def main() -> int:
    _validate_entry(ENTRY_TEXT)
    path = _output_path()
    with open(path, "w", encoding="utf-8", newline="\n") as handle:
        handle.write(ENTRY_TEXT)
    with open(path, "r", encoding="utf-8") as handle:
        written = handle.read()
    assert written == ENTRY_TEXT, "written entry differs from ENTRY_TEXT"
    _validate_entry(written)
    return 0


if __name__ == "__main__":
    sys.exit(main())
