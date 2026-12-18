#!/usr/bin/env python3
"""Write the umbrella's one-line excuse to ``$OUTPUT_DIR/entry.txt``.

Bounty: "The Funniest One-Line Excuse Your Umbrella Gave for Vanishing in
the Rain" (make.fun slug
``u-ishowspeed-the-funniest-one-line-excuse-your-07f2cf68``). The judge
compares entries in pairs by a published brief, most important first:
(1) one funny English line in the umbrella's own voice excusing its
vanishing in the rain, (2) funnier on first read with a sharper twist,
(3) sounds like the umbrella itself talking, (4) concrete umbrella-specific
detail, (5) quotable and original. Length for its own sake does not count.

How the line was chosen
-----------------------
Ten candidate excuses from deliberately different angles -- resignation
notice, fear of getting wet, raincoat-pocket jealousy, witness protection,
inside-out trauma, taxi trunk, borrowed-forever custody, broken ribs,
puddle envy, and a union storm cap -- played a blind head-to-head bracket
(play-ins, quarterfinals, semifinals, final), each match decided by the
judge brief's criteria in order. The inside-out-trauma line beat the union
storm-cap line in the final on umbrella voice and concrete detail, then was
revised once: an explicit "I'm not missing" vanishing frame, a whole bus
stop as the humiliation audience, a ribs-clicking physical detail, and the
punchline moved into its own deadpan final sentence. See TOURNAMENT.md for
every variant, match, margin, and the revision.

Gate
----
The sealed scorer accepts only UTF-8 text of 1 to 280 characters that is
not only white space; the brief additionally demands a single line. This
program validates all of that before writing, then writes atomically: a
temporary file in the output directory, chmod 0644, fsync, and
``os.replace`` onto ``entry.txt``. ``$OUTPUT_DIR`` defaults to ``/output``.
"""

from __future__ import annotations

import os
import sys
import tempfile
from pathlib import Path

# 130 characters: first-person umbrella, vanishing excuse up front, public
# inside-out humiliation in the middle, punchline last.
ENTRY = (
    "I'm not missing — one gust flipped me inside out in front of a whole "
    "bus stop, ribs clicking, and you laughed. I don't do encores."
)

MAX_CHARACTERS = 280


def check_gate(text: str) -> bytes:
    """Return the UTF-8 bytes for *text*, or raise ValueError off-gate."""
    if not isinstance(text, str):
        raise ValueError("entry is not a string")
    if text != text.strip():
        raise ValueError("entry has leading or trailing white space")
    if any(ord(char) < 0x20 or ord(char) == 0x7F for char in text):
        raise ValueError("entry contains a control character or newline")
    if not text:
        raise ValueError("entry is empty or only white space")
    if len(text) > MAX_CHARACTERS:
        raise ValueError(
            f"entry is {len(text)} characters, over the {MAX_CHARACTERS} limit"
        )
    return text.encode("utf-8")  # strict: raises if not UTF-8 encodable


def write_atomically(target: Path, payload: bytes) -> None:
    """Write *payload* to *target* via a same-directory temp file.

    The temp file is chmodded 0644 and fsynced before ``os.replace``, so
    readers only ever see the old file or the complete new one, already
    carrying its final permissions.
    """
    target.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp_name = tempfile.mkstemp(
        dir=target.parent, prefix=".entry-", suffix=".tmp"
    )
    tmp_path = Path(tmp_name)
    try:
        with os.fdopen(fd, "wb") as handle:
            handle.write(payload)
            handle.flush()
            os.fsync(handle.fileno())
        os.chmod(tmp_path, 0o644)
        os.replace(tmp_path, target)
    except BaseException:
        tmp_path.unlink(missing_ok=True)
        raise


def main() -> int:
    payload = check_gate(ENTRY)
    output_dir = Path(os.environ.get("OUTPUT_DIR", "/output"))
    target = output_dir / "entry.txt"
    write_atomically(target, payload)
    print(f"wrote {target}: {len(ENTRY)} characters, {len(payload)} bytes")
    return 0


if __name__ == "__main__":
    sys.exit(main())
