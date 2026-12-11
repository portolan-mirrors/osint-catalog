"""Shared style and tile helpers for build_ucdp-ged.py and build_ucdp-candidate.py.

Both collections carry the identical UCDP GED schema (see ucdp_common.py and
ucdp_columns.py), so they share a style set: fatalities, violence type, geo
precision and region are measured and styled the same way in both. Only the
default differs (fatalities for ucdp-ged, recency for ucdp-candidate), per
docs/style-checkpoint.md.

This module only reads the already-built GeoParquet to measure classes and
bands; it never changes a column or rebuilds data. See osint_styles.py for
the palette rules this module follows (red for fatalities and destruction
only, one hue family a group, gray for an imprecise position).
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import osint_styles as st  # noqa: E402

# Geo precision classes in coarse-to-fine order, reversed below for the ramp
# so the most precise class gets the darkest colour. "country" is a
# centroid, not a located point, so it always gets osint_styles.IMPRECISE,
# never a ramp colour: AGENTS.md "A country-precision row is a country
# centroid, not a located incident."
GEO_PRECISION_ORDER = ["adm1", "adm2", "locality", "exact"]


def geo_precision_pairs(cid: str, classes_present: list[str]) -> list[tuple[str, str]]:
    """Colour pairs for geo_precision: a ramp for the 4 tiers, gray for country.

    `classes_present` is whatever osint_styles.classes() found in the built
    file, so a class the data does not hold is never listed (the catalog's
    hard rule: a match must not list a class no row holds).
    """
    ramp = dict(zip(GEO_PRECISION_ORDER, st.ramp(cid, len(GEO_PRECISION_ORDER))))
    pairs = []
    for cls in classes_present:
        if cls == "country":
            pairs.append((cls, st.IMPRECISE))
        elif cls in ramp:
            pairs.append((cls, ramp[cls]))
        # Any other geo_precision value is unexpected; leave it to the match
        # fallback rather than guessing a colour, so a genuinely new class
        # is visible as "falls back" in tests/test_styles.py's notes.
    return pairs


def _hex_to_rgb(h: str) -> tuple[int, int, int]:
    h = h.lstrip("#")
    return int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)


def _rgb_to_hex(c: tuple[float, float, float]) -> str:
    return "#" + "".join(f"{max(0, min(255, round(v))):02x}" for v in c)


def red_steps(n: int) -> list[str]:
    """`n` colours across osint_styles.RED_RAMP's 5 stops, light to dark.

    RED_RAMP has exactly 5 stops. A step style rarely has exactly 5 bands
    (ucdp-ged's civilian-deaths step has 4), so this interpolates between
    RED_RAMP's stops the same way osint_styles.ramp() interpolates between
    a group's 3 hues, rather than slicing the list and losing the dark end.
    """
    stops = [_hex_to_rgb(c) for c in st.RED_RAMP]
    if n < 1:
        return []
    if n == 1:
        return [st.RED_RAMP[len(stops) // 2]]
    out = []
    span = len(stops) - 1
    for i in range(n):
        pos = (i / (n - 1)) * span
        lo = min(int(pos), span - 1)
        f = pos - lo
        a, b = stops[lo], stops[lo + 1]
        out.append(_rgb_to_hex(tuple(a[k] + (b[k] - a[k]) * f for k in range(3))))
    return out


def month_index_expr(field: str = "event_date") -> list:
    """A MapLibre expression for `field` (a 'YYYY-MM-DD' tile property) as
    year * 12 + month, an integer that increases by 1 a calendar month.

    This is not a `match` or a `step`, so tests/test_styles.py's per-class
    data check does not apply to it (that check only reads `match` and
    `step` colour expressions). It is the only way to get a continuous,
    ordered value out of a date property in a vector tile: PMTiles stores
    every property as a string, number or boolean, and a GeoParquet DATE
    column becomes a plain 'YYYY-MM-DD' string (verified by tiling a sample
    and decoding it back with `tylertoo decode`), never a number.
    """
    g = ["get", field]
    return ["+",
            ["*", ["to-number", ["slice", g, 0, 4]], 12],
            ["to-number", ["slice", g, 5, 7]]]


def recency_stops(min_index: int, max_index: int, cid: str) -> list:
    """Interpolate stops, one a calendar month from `min_index` to
    `max_index` inclusive, light (oldest) to dark (newest).

    Built from the measured min/max month index in the file, never
    hand-written, so a future rebuild with a different span is not
    silently mis-coloured.
    """
    n = max_index - min_index + 1
    if n < 2:
        # A single month of data: 2 stops of the same colour, which is a
        # valid `interpolate` and reads as one flat colour.
        colour = st.hues(cid)[1]
        return [min_index, colour, max_index if max_index > min_index else min_index + 1, colour]
    colours = st.ramp(cid, n)
    out: list = []
    for i, idx in enumerate(range(min_index, max_index + 1)):
        out += [idx, colours[i]]
    return out
