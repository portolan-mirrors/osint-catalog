"""Numeric parsing of the GUR vessel detail page.

The first build found three vessels whose build year was wrong. The old
helper removed every non-digit character and joined what was left, so
"2011 / 2015 / 2020" became 201120152020. GUR gives several years when a
vessel was rebuilt, and it sometimes appends a code to the year.
"""
import pytest
from gur.parse_vessel import first_int, first_float, build_year


@pytest.mark.parametrize("raw,want", [
    ("47994", 47994),
    ("28822", 28822),
    ("2007HQZS3", 2007),            # a stray code follows the year
    ("2011 / 2015 / 2020", 2011),   # several years: take the first
    ("1,234", 1234),                # a comma groups thousands
    ("12,345,678", 12345678),
    ("", None),
    ("n/a", None),
    (None, None),
])
def test_first_int(raw, want):
    assert first_int(raw) == want


@pytest.mark.parametrize("raw,want", [
    ("180", 180.0),
    ("274.5", 274.5),
    ("1,234.5", 1234.5),
    ("", None),
    (None, None),
])
def test_first_float(raw, want):
    assert first_float(raw) == want


@pytest.mark.parametrize("raw,want", [
    ("2003", 2003),
    ("2011 / 2015 / 2020", 2011),
    ("2007HQZS3", 2007),
    ("2800", None),   # GUR's own typo. Out of range, so the field is empty.
    ("1849", None),   # before the first plausible year
    ("", None),
    (None, None),
])
def test_build_year(raw, want):
    assert build_year(raw) == want
