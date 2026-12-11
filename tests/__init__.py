"""Makes tests/ a package, so pytest imports tests/test_links.py, tests/test_publish.py
and tests/test_tiles.py as tests.test_links etc.

tests/gur/ is a separate, unpackaged pytest suite (no tests/gur/__init__.py,
not this port's to touch) with its own test_links.py, test_publish.py and
test_tiles.py. Without this file, a bare `pytest tests` fails to collect:
pytest imports a test module with no __init__.py by its bare file name, and
two files named test_tiles.py in different directories cannot both be the
module "test_tiles". Packaging tests/ (and not tests/gur/) gives the catalog
gates the dotted name "tests.test_tiles" and leaves tests/gur/test_tiles.py
as the bare "test_tiles" it already was, so both collect with no edit to
tests/gur/.
"""
