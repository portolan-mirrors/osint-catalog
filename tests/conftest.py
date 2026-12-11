"""Pytest collection settings local to tests/.

The catalog gates ported into this directory (test_links.py,
test_boundary.py, test_conformance.py, test_publish.py, test_queries.py,
test_raster_samples.py, test_stac_valid.py, test_styles.py,
test_upload_data.py) are plain scripts, carried over unchanged in shape from
the sibling catalog this repo copies its tooling from. Each one runs its
whole gate at import time and most call `raise SystemExit(...)` straight
from module level, on both the pass path and the skip path. tests/run_all.py
runs every one of them with `python3 tests/test_<name>.py`, exactly as the
sibling does.

Pytest's import machinery has no way to load a module without running it.
A bare `pytest tests` would therefore import every one of those scripts too,
and the first `SystemExit` raised during that import aborts the whole
pytest session (INTERNALERROR) rather than reporting one failing file.
`collect_ignore` keeps pytest from importing them at all, so `pytest tests`
collects only the real pytest modules: test_tiles.py (this port's own
tylertoo gate) and tests/gur/ (the GUR scraper's own pytest package, not
this port's to touch). It changes nothing about what the plain scripts
check: run_all.py still runs every one of them.
"""
collect_ignore = [
    "test_boundary.py",
    "test_conformance.py",
    "test_links.py",
    "test_publish.py",
    "test_queries.py",
    "test_raster_samples.py",
    "test_stac_valid.py",
    "test_styles.py",
    "test_upload_data.py",
]
