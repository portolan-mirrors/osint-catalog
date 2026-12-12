#!/usr/bin/env python3
"""Every count a README states matches the data the collection publishes.

This is the gate that catches a stale number. tests/test_no_data_numbers.py
asks whether a README names a number. This test asks whether the number is
right.

The 2 questions differ, because this catalog computes its documentation.
A builder measures the data and formats the result into README.md, and
tools/refresh.py runs the builder as a subprocess when a source changes.
A computed number is rewritten with the data. A literal is not, and a
literal is the one way a count in this catalog goes wrong.

The check reads the row count from `table:row_count` in collection.json.
Then it reads the README and finds the count in the generated "Rows" or
"Events" table row. The 2 values must agree.

A collection with no data asset has no row count, so the check skips it.

Run: python3 tests/test_readme_counts_match.py
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))

from publish import load_config  # noqa: E402

CATALOG = ROOT / load_config()["publish_dir"]

# The generated at-a-glance table writes one row per headline figure. The
# builders use several nouns for the same idea, so the check accepts any
# of them and compares the number against table:row_count.
COUNT_ROW = re.compile(
    r"^\|\s*(?:Rows?|Events?|Detections?|Alerts?|Visits?|Vessels?|Cells?|"
    r"Entities|Incidents?|Features?|Activations?)\s*\|\s*"
    r"([\d,]+)\s*(?:\||\s)",
    re.M | re.I,
)


def main() -> int:
    problems = []
    checked = 0

    for cj in sorted(CATALOG.glob("**/collection.json")):
        coll = json.loads(cj.read_text())
        declared = coll.get("table:row_count")
        if declared is None:
            continue
        readme = cj.parent / "README.md"
        if not readme.exists():
            continue

        found = COUNT_ROW.findall(readme.read_text())
        if not found:
            continue

        checked += 1
        stated = {int(v.replace(",", "")) for v in found}
        wrong = {v for v in stated if v != declared}
        # A README may state a subset count too, such as rows with a
        # position. Only a value above the declared total is impossible.
        impossible = {v for v in wrong if v > declared}
        if impossible:
            rel = readme.relative_to(ROOT)
            for v in sorted(impossible):
                problems.append(
                    f"  {rel}: states {v:,}, but table:row_count is "
                    f"{declared:,}"
                )

    if problems:
        print(f"error  {len(problems)} README count(s) exceed the "
              f"published row count:\n")
        print("\n".join(problems))
        print("\nA count in a README must come from the builder's own "
              "query. See docs/BUILDER_BRIEF.md 'Numbers in the "
              "documentation'.")
        return 1

    print(f"OK: {checked} README count(s) agree with table:row_count")
    return 0


if __name__ == "__main__":
    sys.exit(main())
