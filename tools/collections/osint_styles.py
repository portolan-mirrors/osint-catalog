"""Shared palette and layer builders for this catalog's styles.

docs/style-checkpoint.md holds the approved palette and the approved style
set. The maintainer approved both on 2026-12-11. This module is the one
place that palette lives, so every collection in a group reads the same.

The rules the palette follows:

- Red means fatalities or destruction. No other style uses red as its main
  hue, so a red map always means that somebody was hurt or something was
  destroyed.
- One hue family per group, so a card grid tells the groups apart.
- Gray means that the position is not precise. A reader must not read a
  country centroid as a real place.

tests/test_styles.py rejects a `match` that lists a value which no row
holds, and a `step` with an empty band. So every list of classes here
comes from a DuckDB count against the built file, never from a guess.
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import osintcommon as mc  # noqa: E402

# --- Hue per group -----------------------------------------------------------
# Each entry is (dark, anchor, light). The anchor is the single-colour
# default. The dark and light ends build a ramp.
GROUP_HUES: dict[str, tuple[str, str, str]] = {
    "conflict-events": ("#7f2704", "#e6550d", "#fdd0a2"),
    "gdelt": ("#3f007d", "#756bb1", "#dadaeb"),
    "shadow-fleet-sanctions": ("#00441b", "#238b8b", "#ccece6"),
    "damage-assessments": ("#67000d", "#cb181d", "#fee0d2"),
    "signals": ("#993404", "#fe9929", "#ffffd4"),
    "investigations": ("#08306b", "#4292c6", "#deebf7"),
    # Slate, for the reference group. A reference collection holds no data.
    # It points at another Portolan catalog. A neutral hue separates such a
    # pointer from the data that this catalog hosts.
    "reference": ("#252525", "#636363", "#d9d9d9"),
    # all-conflict-events has no group (AGENTS.md "Catalog shape": the
    # featured entry point sits at the catalog root). osint_styles.hues()
    # keys on coll_path(cid).split("/")[0], which for a groupless id is the
    # id itself, so this entry is keyed by the collection id, not a group
    # slug. A derived collection should not borrow a source group's hue
    # (tools/derived_common.py SLATE), so its own styles get this one:
    # neutral slate/graphite, matching derived_common.SLATE so every
    # derived collection in this catalog (this one, and sanctioned-vessels
    # once built) reads as "computed here" at a glance. The one style that
    # deliberately breaks this rule is `all-conflict-events`'s own "source"
    # style, which re-exposes each INPUT collection's hue instead (see
    # build_all-conflict-events.py), so a reader can see which producer
    # reported each event.
    "all-conflict-events": ("#22262b", "#4a4f57", "#c7ccd1"),
}

# Red, for fatalities and destruction only. 5 steps, light to dark.
RED_RAMP = ["#fee5d9", "#fcae91", "#fb6a4a", "#de2d26", "#a50f15"]

# Gray, for a position that is not precise.
IMPRECISE = "#969696"
PRECISE = "#2166ac"

# A qualitative ramp for a category with no order. Colour-blind safe, from
# Paul Tol's muted scheme.
QUALITATIVE = ["#332288", "#88ccee", "#44aa99", "#117733", "#999933",
               "#ddcc77", "#cc6677", "#882255", "#aa4499", "#661100",
               "#6699cc", "#888888"]


def hues(collection_id: str) -> tuple[str, str, str]:
    """The (dark, anchor, light) hue for this collection's group."""
    group = mc.coll_path(collection_id).split("/")[0]
    if group not in GROUP_HUES:
        raise SystemExit(f"osint_styles.hues: no hue for group {group!r}. "
                         f"Add one, and record it in docs/style-checkpoint.md.")
    return GROUP_HUES[group]


def _hex_to_rgb(h: str) -> tuple[int, int, int]:
    h = h.lstrip("#")
    return int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)


def _rgb_to_hex(c: tuple[float, float, float]) -> str:
    return "#" + "".join(f"{max(0, min(255, round(v))):02x}" for v in c)


def ramp(collection_id: str, n: int) -> list[str]:
    """`n` colours from this group's light end through its anchor to its dark.

    The colours are interpolated, so no 2 bands of a step legend share a
    colour. An earlier version repeated the anchor, which gave a legend of
    identical swatches.
    """
    dark, anchor, light = hues(collection_id)
    if n < 1:
        return []
    if n == 1:
        return [anchor]
    stops = [_hex_to_rgb(light), _hex_to_rgb(anchor), _hex_to_rgb(dark)]
    out = []
    for i in range(n):
        # Position along the 2 segments light->anchor->dark.
        pos = (i / (n - 1)) * 2
        lo = min(int(pos), 1)
        f = pos - lo
        a, b = stops[lo], stops[lo + 1]
        out.append(_rgb_to_hex(tuple(a[k] + (b[k] - a[k]) * f for k in range(3))))
    return out


# --- Layer builders ----------------------------------------------------------
def circles(collection_id: str, colour, *, layer_id: str,
            radius=None, opacity: float = 0.85,
            source_layer: str | None = None) -> list[dict]:
    """One circle layer. `colour` is a colour or a match/step expression.

    polish_styles() in osintcommon adds a per-class contrast stroke after
    the file is written, so this sets no stroke.
    """
    paint = {"circle-color": colour, "circle-opacity": opacity}
    paint["circle-radius"] = radius if radius is not None else [
        "interpolate", ["linear"], ["zoom"], 2, 1.6, 6, 3, 10, 5, 14, 8]
    return [{
        "id": layer_id,
        "type": "circle",
        "source": collection_id,
        "source-layer": source_layer or collection_id,
        "paint": paint,
    }]


def sqrt_radius(field: str, stops: list[tuple[float, float]]) -> list:
    """Circle radius by a value, square-root scaled.

    A linear radius is unreadable when a field spans 0 to 121,848, as
    ucdp-ged `fatalities` does. Area reads as magnitude, so the radius grows
    with the square root of the value.
    """
    expr: list = ["interpolate", ["linear"], ["sqrt", ["max", ["to-number", ["get", field], 0], 0]]]
    for value, px in stops:
        expr += [value ** 0.5, px]
    return expr


def polygons(collection_id: str, colour, *, layer_id: str,
             opacity: float = 0.8, source_layer: str | None = None) -> list[dict]:
    """One fill layer with a hairline outline."""
    return [{
        "id": layer_id,
        "type": "fill",
        "source": collection_id,
        "source-layer": source_layer or collection_id,
        "paint": {"fill-color": colour, "fill-opacity": opacity,
                   "fill-outline-color": "rgba(0,0,0,0.25)"},
    }]


def classes(parquet: Path, field: str, *, limit: int | None = None,
            where: str | None = None) -> list[tuple[str, int]]:
    """Every value of `field` that at least 1 row holds, most common first.

    Use this to build a `match`. tests/test_styles.py fails a style that
    lists a class which no row holds, so never write the list by hand.
    """
    import duckdb
    con = duckdb.connect()
    con.execute("INSTALL spatial; LOAD spatial;")
    sql = (f"SELECT {field} AS v, count(*) AS n "
           f"FROM read_parquet('{parquet}') "
           f"WHERE {field} IS NOT NULL" + (f" AND {where}" if where else "") +
           " GROUP BY 1 ORDER BY n DESC")
    if limit:
        sql += f" LIMIT {limit}"
    rows = [(r[0], r[1]) for r in con.execute(sql).fetchall()]
    con.close()
    return rows


def nonempty_bands(parquet: Path, field: str, edges: list[float]) -> list[float]:
    """The subset of `edges` whose band holds at least 1 row.

    tests/test_styles.py fails a `step` with an empty band. A band here is
    [edge, next edge), and the base band is below the first edge.
    """
    import duckdb
    con = duckdb.connect()
    con.execute("INSTALL spatial; LOAD spatial;")
    keep = []
    bounds = list(edges) + [None]
    for i, lo in enumerate(edges):
        hi = bounds[i + 1]
        cond = f"{field} >= {lo}" + (f" AND {field} < {hi}" if hi is not None else "")
        n = con.execute(f"SELECT count(*) FROM read_parquet('{parquet}') "
                        f"WHERE {field} IS NOT NULL AND {cond}").fetchone()[0]
        if n:
            keep.append(lo)
    base = con.execute(f"SELECT count(*) FROM read_parquet('{parquet}') "
                       f"WHERE {field} IS NOT NULL AND {field} < {edges[0]}").fetchone()[0]
    con.close()
    if not base and keep:
        # No row sits below the first edge, so that edge would make an empty
        # base band. Drop it and let the next edge start the ramp.
        keep = keep[1:] if len(keep) > 1 else keep
    return keep
