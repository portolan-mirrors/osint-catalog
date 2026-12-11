#!/usr/bin/env python3
"""No README quotes a number measured from the data.

Required by the portolan:automated-catalog-updates skill ("Numbers and
dates in the documentation"): tools/refresh.py re-extracts a mirrored
collection on a schedule, which changes the data, but nothing rewrites the
prose. A sentence like "952,348 conflict events" or "2,162 features" is
correct on the day it is written and wrong on the first refresh that adds
or removes a row. The fix is to point at `table:row_count` in
collection.json and give a query, never to spell out the number in prose.

This is a heuristic, not a parser of English. It flags two patterns in a
README's prose (fenced code blocks and inline code spans are stripped
first, so a SQL `LIMIT 20` or a column's example value never counts):

  1. A comma-grouped number of four or more digits (952,348; 4,271,316).
     Plain prose has little reason to write a number this way except to
     quote a count measured from the data; file sizes, byte counts and
     checksums live in collection.json, not in a comma-grouped sentence.
  2. A number directly followed by a row-shaped noun (rows, events,
     features, records, incidents, vessels, fatalities, visits, parcels,
     designations, entries, aircraft, sites, alerts, detections, protests,
     ports, companies, masters) -- "2,162 features" and "6 ports" both
     trip this, a small schema fact like "4 inputs" or "3 styles" does not,
     because those nouns are not in the list.

Both patterns will occasionally flag a number that is not actually a data
count (a cited external statistic, a dataset version number written with
a comma by mistake). Read each hit; this test does not claim certainty,
only that the README is the wrong place to find out.

Run: python3 tests/test_no_data_numbers.py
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

COMMA_NUMBER = re.compile(r"\b\d{1,3}(?:,\d{3}){1,}\b")

ROW_NOUNS = (
    r"rows?|events?|features?|records?|incidents?|vessels?|"
    r"fatalit(?:y|ies)|visits?|parcels?|designations?|entries|aircraft|"
    r"sites?|alerts?|detections?|protests?|ports?|companies|masters"
)
COUNTED_NOUN = re.compile(
    r"\b\d{1,3}(?:,\d{3})*\s+(?:" + ROW_NOUNS + r")\b", re.IGNORECASE
)


def strip_code(text: str) -> str:
    return INLINE_CODE.sub("", FENCE.sub("", text))


def findings(text: str) -> list[str]:
    hits = []
    for pattern in (COMMA_NUMBER, COUNTED_NOUN):
        for m in pattern.finditer(text):
            # Locate the line for a useful error message.
            line_no = text.count("\n", 0, m.start()) + 1
            line = text.splitlines()[line_no - 1].strip()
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
        print(f"error  {len(problems)} of {len(readmes)} README(s) quote a number "
              "that looks measured from the data:\n")
        for rel, hits in sorted(problems.items()):
            print(f"  {rel} ({len(hits)} hit(s)):")
            for hit in hits[:5]:
                print(f"    {hit}")
            if len(hits) > 5:
                print(f"    ... and {len(hits) - 5} more")
        print(f"\n{sum(len(h) for h in problems.values())} total hit(s) across "
              f"{len(problems)} README(s). Point at table:row_count in "
              "collection.json and a query instead (skill 'Numbers and dates "
              "in the documentation').")
        return 1

    print(f"OK: {len(readmes)} README(s) quote no number measured from the data")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
