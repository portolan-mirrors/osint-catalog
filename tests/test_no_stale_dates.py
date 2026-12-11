#!/usr/bin/env python3
"""No README names the date of an extraction that is not the first one.

Required by the portolan:automated-catalog-updates skill ("Numbers and
dates in the documentation"): tools/refresh.py re-extracts a mirrored
collection on a schedule, so "extracted 2026-12-11" or "current as of
2026-12-11" is wrong the moment the next scheduled run publishes a new
version. Point at the version list in collection.json instead. A sentence
about the *first* version may keep its date (the first version never
changes), so a line that also says "first version" or "first build" is
allowed through.

This test does NOT flag "checked YYYY-MM-DD" -- this catalog's own
convention (AGENTS.md "Before documenting any command, flag, or API,
verify that it exists") uses that phrase constantly to record when a
*documentation claim* (a cadence statement, an API shape) was last
verified against the producer's own page, which has nothing to do with
when this catalog last extracted the data. Only phrases that describe
*this catalog's own extraction or snapshot* trip this gate: "extracted",
"pulled", "downloaded", "snapshot", "built on", "as of" and "current as
of", each followed by an ISO date.

Run: python3 tests/test_no_stale_dates.py
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))

from publish import load_config  # noqa: E402

CATALOG = ROOT / load_config()["publish_dir"]

FENCE = re.compile(r"```.*?```", re.S)
INLINE_CODE = re.compile(r"`[^`\n]*`")

DATE = r"\d{4}-\d{2}-\d{2}"
STALE_PHRASE = re.compile(
    r"\b(?:extracted|pulled|downloaded|snapshot(?:ted)?|built)\s+(?:on\s+)?"
    rf"{DATE}\b"
    r"|\bas of\s+" + DATE + r"\b"
    r"|\bcurrent(?:ly)? as of\s+" + DATE + r"\b",
    re.IGNORECASE,
)
FIRST_VERSION = re.compile(r"first (?:version|build|release|extract)", re.IGNORECASE)


def strip_code(text: str) -> str:
    return INLINE_CODE.sub("", FENCE.sub("", text))


def findings(text: str) -> list[str]:
    hits = []
    lines = text.splitlines()
    for m in STALE_PHRASE.finditer(text):
        line_no = text.count("\n", 0, m.start()) + 1
        line = lines[line_no - 1].strip()
        if FIRST_VERSION.search(line):
            continue
        hits.append(f"line {line_no}: {m.group(0)!r} in {line[:120]!r}")
    return hits


def main() -> int:
    if not CATALOG.exists():
        print("skip: no catalog/ yet; nothing built")
        return 0

    readmes = sorted(CATALOG.rglob("README.md"))
    if not readmes:
        print("skip: no README.md under catalog/ yet")
        return 0

    problems: dict[str, list[str]] = {}
    for path in readmes:
        hits = findings(strip_code(path.read_text()))
        if hits:
            problems[path.relative_to(ROOT).as_posix()] = hits

    if problems:
        print(f"error  {len(problems)} of {len(readmes)} README(s) name an "
              "extraction date that is not the first version:\n")
        for rel, hits in sorted(problems.items()):
            print(f"  {rel} ({len(hits)} hit(s)):")
            for hit in hits[:5]:
                print(f"    {hit}")
            if len(hits) > 5:
                print(f"    ... and {len(hits) - 5} more")
        print(f"\n{sum(len(h) for h in problems.values())} total hit(s) across "
              f"{len(problems)} README(s). Point at the version list in "
              "collection.json instead (skill 'Numbers and dates in the "
              "documentation'); a sentence about the first version may keep "
              "its date if it says so ('first version'/'first build').")
        return 1

    print(f"OK: {len(readmes)} README(s) name no stale extraction date")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
