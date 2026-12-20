#!/usr/bin/env python3
"""Entry for "The Funniest One-Line Text From Your Alarm Clock After
the Fifth Snooze".

Writes one line (max 139 characters) to /output/entry.txt: the text
your alarm clock sends after the fifth snooze. Standard library only;
deterministic.
"""

import os
import sys
import tempfile

MAX_CHARS = 139

# Draft texts, scored below: the brief wants a specific, relatable
# detail (the blanket, the boss, last night's promise) over a generic
# wake-up joke, and a clock that has clearly given up on you.
CANDIDATES = [
    "Wake up. This is your fifth snooze and honestly I am embarrassed "
    "for both of us.",
    "You hit snooze five times, so I've told your boss you're "
    "'circling back' from bed and the meeting starts without pants.",
    "Fifth snooze. Fine. I'll wake your boss instead and tell him "
    "the blanket has custody of you now.",
    "Last night you promised me 6 a.m. like it was a wedding vow. "
    "It is now 6:45 and I want a divorce.",
]

BEATS = {"fifth snooze": 2, "boss": 2, "blanket": 2, "custody": 3,
         "pants": 1, "divorce": 1, "embarrassed": 1}


def score(line):
    """Rank a draft: specific-detail beats, minus rambling."""
    text = line.lower()
    points = sum(weight for beat, weight in BEATS.items() if beat in text)
    if len(line) > MAX_CHARS or "\n" in line:
        points -= 100
    return points - len(line) / 1000


LINE = max(CANDIDATES, key=score)


def main():
    # Gate check before writing anything: one line, 1..139 characters.
    if not (1 <= len(LINE) <= MAX_CHARS) or "\n" in LINE or not LINE.strip():
        print(f"error: line fails gate ({len(LINE)} chars)", file=sys.stderr)
        return 1
    override = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if override:
        dest = os.path.join(override, "entry.txt")
    elif os.path.isdir("/output"):
        dest = "/output/entry.txt"
    else:
        dest = os.path.join(
            os.path.dirname(os.path.abspath(__file__)), "output", "entry.txt"
        )
    dest_dir = os.path.dirname(dest)
    # Never chmod the output directory itself: in the grader /output is
    # a root-owned mount point and chmod there fails with EPERM.
    os.makedirs(dest_dir, exist_ok=True)
    # Atomic write via a staged file, chmodded 0644 before the rename
    # (mkstemp defaults to 0600, unreadable by the grader's user), so
    # two runs produce byte-identical output.
    fd, staged = tempfile.mkstemp(dir=dest_dir, prefix=".entry-", suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as fh:
            fh.write(LINE + "\n")
        os.chmod(staged, 0o644)
        os.replace(staged, dest)
    except BaseException:
        try:
            os.unlink(staged)
        except OSError:
            pass
        raise
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
