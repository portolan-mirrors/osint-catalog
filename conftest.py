"""Put the repository's tools/ directory on sys.path for the test run.

The GUR scraper is a package at tools/gur/. Its tests import it as `gur`.
The catalog tooling at tools/*.py imports as `osintcommon` and the rest.
This file runs before test collection, so both import paths work from a
plain `pytest` call and from tests/run_all.py.
"""
import sys
from pathlib import Path

TOOLS = Path(__file__).resolve().parent / "tools"
if str(TOOLS) not in sys.path:
    sys.path.insert(0, str(TOOLS))
