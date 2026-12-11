"""Helpers shared by the collection builders, over and above osintcommon.py.

The filename `eunat.py` is kept from the sibling maritime-data-catalog, where this
module held the helpers its builders shared. docs/BUILDER_BRIEF.md "Step 0" lists it
under "same names", so builders import it as `eunat` whatever catalog it sits in.
Its content is new: the palettes, the geo-precision helper and most of the glyph
work below are specific to this catalog's OSINT themes, not the maritime ones.

What this module holds:

- `POINT_ONLY`: the geometry-type filter a circle layer needs when its source is a
  polygon or line tileset (BUILDER_BRIEF "Styles").
- Palettes: one named, non-red hue family per group, a shared geo-precision ramp,
  and the two ramps where red is allowed (fatalities, destruction).
- `wfs_pages`: page a WFS 2.0 layer to JSON files in source_dir via
  osintcommon.download. Kept for a builder that meets a producer who serves one,
  though none of this catalog's sources do yet.
- `local_metrics`: area and minimum-rotated-rectangle length and width in metres,
  computed on a local equirectangular projection. Good to well under 1% at a
  city or site scale, not at the scale of a whole admin area: project that
  properly or use a geodesic area.
- `poly_layers`: the fill, outline and collapsed-point layers a polygon style needs.
- `finish`: the common tail of every builder (write the collection twice so the
  thumbnail is included, README, AGENTS.md).
"""
from __future__ import annotations

import json
import math
import re
import sys
from pathlib import Path

import numpy as np
import shapely

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import osintcommon as mc  # noqa: E402

UA_NOTE = "pages fetched with osintcommon.download (curl)"

# ---------------------------------------------------------------------------
# Geometry-type filter
# ---------------------------------------------------------------------------
# A circle layer whose source is a polygon or line tileset needs this filter, so it
# draws only the point tylertoo keeps for a feature collapsed at low zoom (a
# damage-assessment polygon far below one pixel at a world zoom, for example).
# BUILDER_BRIEF "Styles": "A circle layer on a polygon or line source needs a
# geometry-type filter (eunat.POINT_ONLY)."
POINT_ONLY = ["==", ["geometry-type"], "Point"]


# ---------------------------------------------------------------------------
# Palettes
# ---------------------------------------------------------------------------
# Red carries one meaning across every style this catalog ships: fatalities or
# destroyed structures. No palette below this comment uses red for anything else.
# BUILDER_BRIEF "Styles": "use no gore-coded palettes, and do not use red for
# 'all events'. Keep red for fatalities and destruction, so it carries meaning."
#
# FATALITY_RAMP: a sequential step scale for a fatality or death count (UCDP
# `best`, GED `deaths_civilians`). Light is zero or near zero. Dark is many.
FATALITY_RAMP = ["#fcebea", "#f2b4a7", "#df7a5e", "#bf3a28", "#7a1410"]

# DESTRUCTION_RAMP: a sequential step scale for a damage class (UNOSAT
# "destroyed", "severe damage", "moderate damage", "possible damage"). Light is
# slight damage. Dark is destroyed. styles-plan.md: "Red ramp for damage class
# only."
DESTRUCTION_RAMP = ["#fbe9e7", "#f0ad9f", "#da6a52", "#b22f1e", "#6e0f0c"]

# Geo precision: one shared ramp for every event collection (BUILDER_BRIEF "Event
# collections share a core": `geo_precision` is `exact`, `locality`, `adm2`,
# `adm1` or `country`). A reader learns this ramp once and reads it the same way
# on any collection's map. Exact is the strongest color. Country is the
# faintest, so a glance shows how much of a layer sits on a centroid rather than
# a reported position. This ramp is blue-gray on purpose: it is not a group
# palette, and it must not compete with any group's own hue or with red.
PRECISION_ORDER = ["exact", "locality", "adm2", "adm1", "country"]
PRECISION_PALETTE = {
    "exact": "#1a2f45",
    "locality": "#2f5673",
    "adm2": "#5c84a0",
    "adm1": "#9db9cc",
    "country": "#dbe6ec",
}


def precision_match(column: str = "geo_precision") -> list:
    """A `match` color expression over a normalized geo_precision column.

    Builds on osintcommon.match, so every builder styles precision the same
    way. A value outside PRECISION_ORDER draws as the faintest color, the
    same as `country`, rather than failing the build: call
    derived_common.verify_match_branches first to catch a value that should
    not be there instead of relying on this fallback.
    """
    pairs = [(key, PRECISION_PALETTE[key]) for key in PRECISION_ORDER]
    return mc.match(column, pairs, fallback=PRECISION_PALETTE["country"])


# One hue family per group (AGENTS.md "Catalog shape"), so two collections from
# different groups stay distinguishable on the same map. Each is a dict of
# named categorical colors; a builder picks the subset and order its own
# column needs, which is also how sibling collections in one group stay
# distinguishable from each other. None of these is red.

# conflict-events: indigo, amber and plum, for UCDP's violence-type codes and
# similar categorical axes (revision status, protest claim type).
CONFLICT_EVENTS_PALETTE = {
    "state-based": "#3b4f84",
    "non-state": "#c77f1f",
    "one-sided": "#7a4a8c",
    "other": "#9aa3bd",
}

# gdelt: teal and green, for QuadClass and the CAMEO root codes. Even the
# "material conflict" branch stays teal, not red: GDELT covers far more
# material-conflict rows than this catalog has fatality data for, so coloring
# that branch red would read as a fatality count it is not.
GDELT_PALETTE = {
    "verbal-cooperation": "#2f8f7a",
    "material-cooperation": "#1f6f6b",
    "verbal-conflict": "#6fae8a",
    "material-conflict": "#0e4d49",
}

# shadow-fleet-sanctions: steel blue and slate, for a vessel's flag, AIS status
# or sanctioning body.
SHADOW_FLEET_PALETTE = {
    "russian-port": "#324a73",
    "foreign-port": "#7488ab",
    "ais-shutdown": "#50618c",
    "sanctioned": "#1c2d4d",
}

# damage-assessments: teal, for confidence and sensor axes. The damage class
# itself is the one place this group uses red: DESTRUCTION_RAMP above, never
# this dict.
DAMAGE_PALETTE = {
    "high-confidence": "#2f6f6e",
    "medium-confidence": "#6fa6a5",
    "low-confidence": "#c3dcdb",
}

# investigations: plum and rose, for a category or a verification level. Rose
# stays far lighter than FATALITY_RAMP's reds, so it is never mistaken for a
# fatality encoding.
INVESTIGATIONS_PALETTE = {
    "verified": "#6a3e75",
    "under-review": "#a07cae",
    "unverified": "#d6c3dd",
}

# frontlines: olive and khaki, for a control-of-terrain state. Both of this
# group's collections are link-only (no hosted geometry), so this palette is
# kept for the day a builder needs it for a thumbnail or a future mirror.
FRONTLINES_PALETTE = {
    "controlled": "#5c6b2f",
    "contested": "#9aa35c",
    "unclear": "#c9cfa0",
}

# signals: amber and gold, for fire-radiative-power bands and day-versus-night.
# Warm, but not red: a fire detection is a signal to check, not a fatality.
SIGNALS_PALETTE = {
    "day": "#caa618",
    "night": "#7a6610",
    "high-frp": "#e8c94a",
    "low-frp": "#f5e9b8",
}


# ---------------------------------------------------------------------------
# Downloads
# ---------------------------------------------------------------------------
def wfs_pages(base: str, typename: str, dest: Path, *, count: int = 1000, sortby: str = "cleabs",
              force: bool = False) -> tuple[list[Path], int]:
    """Download a WFS 2.0 layer as GeoJSON pages (EPSG:4326, stable order). Returns (files, hits)."""
    hits_file = mc.download(
        f"{base}?SERVICE=WFS&VERSION=2.0.0&REQUEST=GetFeature&TYPENAMES={typename}&RESULTTYPE=hits",
        dest / f"{typename.replace(':', '_')}_hits.xml", force=force)
    hits = int(re.search(r'numberMatched="(\d+)"', hits_file.read_text()).group(1))
    files = []
    for i, start in enumerate(range(0, hits, count)):
        url = (f"{base}?SERVICE=WFS&VERSION=2.0.0&REQUEST=GetFeature&TYPENAMES={typename}"
               f"&OUTPUTFORMAT=application/json&SRSNAME=EPSG:4326&SORTBY={sortby}"
               f"&COUNT={count}&STARTINDEX={start}")
        files.append(mc.download(url, dest / f"{typename.replace(':', '_')}_{i:03d}.json", force=force))
    return files, hits


def _local(geom, lat0, lon0):
    """Project a lon/lat geometry to metres around (lat0, lon0)."""
    kx = 111_320.0 * math.cos(math.radians(lat0))
    ky = 110_574.0
    return shapely.transform(geom, lambda c: np.column_stack(((c[:, 0] - lon0) * kx, (c[:, 1] - lat0) * ky)))


# ---------------------------------------------------------------------------
# Geometry metrics
# ---------------------------------------------------------------------------
def local_metrics(geom) -> tuple[float, float, float]:
    """(area_m2, length_m, width_m) of a lon/lat polygon; length and width are the sides of its
    minimum rotated rectangle, in metres, on a local equirectangular projection."""
    c = geom.representative_point()
    g = _local(geom, c.y, c.x)
    rect = g.minimum_rotated_rectangle
    if rect.geom_type != "Polygon":
        return float(g.area), 0.0, 0.0
    xs, ys = rect.exterior.coords.xy
    s1 = math.hypot(xs[1] - xs[0], ys[1] - ys[0])
    s2 = math.hypot(xs[2] - xs[1], ys[2] - ys[1])
    return float(g.area), max(s1, s2), min(s1, s2)


# ---------------------------------------------------------------------------
# Docs helpers
# ---------------------------------------------------------------------------
def pct(a, b) -> str:
    return f"{100 * a / b:.1f}%" if b else "n/a"


def md_table(rows: list[tuple], head: tuple[str, ...]) -> str:
    out = ["| " + " | ".join(head) + " |", "|" + "|".join("---:" if i else "---" for i in range(len(head))) + "|"]
    for r in rows:
        out.append("| " + " | ".join(f"{c:,}" if isinstance(c, int) else str(c) for c in r) + " |")
    return "\n".join(out)


def check_columns(parquet: Path, documented: list[str]) -> None:
    import duckdb
    cols = [r[0] for r in duckdb.connect().execute(f"DESCRIBE SELECT * FROM '{parquet}'").fetchall()]
    want = set(documented) | {"geometry", "bbox"}
    if set(cols) != want:
        raise SystemExit(f"column mismatch: undocumented {set(cols) - want}, missing {want - set(cols)}")


# ---------------------------------------------------------------------------
# Styles and the common builder tail
# ---------------------------------------------------------------------------
def poly_layers(cid: str, colour, *, layer_id: str, flt=None, opacity: float = 0.8, line_width=None) -> list[dict]:
    """A fill layer coloured by `colour`, an outline layer, and a dot layer, in the same colours.

    The legend comes from the fill layer's match or step. The dot layer draws the points
    tylertoo writes for a builder that passes `--collapse`: a UNOSAT damage polygon or an
    admin area for an air-raid alert is far below one pixel at a world zoom, so the tiles
    carry it as a point there, and a fill layer does not draw a point. The dot layer is a
    circle layer on a fill or line source, so it always carries POINT_ONLY (BUILDER_BRIEF
    "Styles"), combined with the caller's own filter when there is one. It draws nothing
    at the zooms that carry the polygon, so a style for a large admin polygon can keep it
    too."""
    lw = line_width or ["interpolate", ["linear"], ["zoom"], 4, 0.4, 10, 0.8, 14, 1.4]
    fill = {"id": layer_id, "type": "fill", "source": cid, "source-layer": cid,
            "paint": {"fill-color": colour, "fill-opacity": opacity}}
    line = {"id": layer_id + "-outline", "type": "line", "source": cid, "source-layer": cid,
            "paint": {"line-color": colour, "line-width": lw}}
    dot = {"id": layer_id + "-dot", "type": "circle", "source": cid, "source-layer": cid,
           "paint": {"circle-color": colour,
                     "circle-radius": ["interpolate", ["linear"], ["zoom"], 0, 1.6, 4, 2.4, 8, 3.2],
                     "circle-opacity": opacity}}
    if flt:
        fill["filter"] = flt
        line["filter"] = flt
        dot["filter"] = ["all", flt, POINT_ONLY]
    else:
        dot["filter"] = POINT_ONLY
    return [fill, line, dot]


def finish(cid: str, *, title: str, description: str, keywords: list[str], columns: list[dict],
           styles_meta: list[dict], readme: str, agents: str, parquet: Path, pmtiles: Path,
           bbox: list[float], temporal: tuple[str, str | None], row_count: int,
           data_title: str, pmtiles_title: str, window: str, extra_fields: dict | None = None,
           marker: float = 7.0) -> None:
    cdir = mc.catalog_dir(cid)
    for attempt in range(2):
        mc.write_collection(collection_id=cid, title=title, description=description, keywords=keywords,
                            bbox=bbox, temporal=temporal, row_count=row_count, columns=columns,
                            data_path=parquet, data_title=data_title, pmtiles_path=pmtiles,
                            pmtiles_title=pmtiles_title, styles=styles_meta, extra_fields=extra_fields)
        if attempt == 0:
            thumbnail(cid, window, marker=marker)
    mc.write_readme(cid, readme)
    (cdir / "AGENTS.md").write_text(agents)
    mc.log(cid, f"done: {mc.browser_url(mc.coll_path(cid) + '/collection.json')}")


def thumbnail(cid: str, window: str, marker: float = 7.0) -> None:
    """Like tools/thumbnail.py, but also draws a dot on every polygon's representative point.

    A UNOSAT damage polygon, an air-raid admin area, or a small frontline salient is at most
    a few kilometres to a few hundred kilometres across, so at a world-view scale
    tools/thumbnail.py draws it as a speck or not at all. This reuses its land layer and
    colour-expression evaluator, and adds the dots. A point layer gets dots only, and a
    collection that mixes polygons and points gets both. Use tools/thumbnail.py itself for a
    collection that is large polygons only."""
    import matplotlib
    matplotlib.use("Agg")
    import geopandas as gpd
    import matplotlib.pyplot as plt
    import thumbnail as th

    coll_dir = mc.CATALOG / mc.coll_path(cid)
    coll = json.loads((coll_dir / "collection.json").read_text())
    default = next(a for a in coll["assets"].values() if "default" in a.get("roles", []))
    style = json.loads((coll_dir / default["href"]).read_text())
    layer = next(l for l in style["layers"] if l["type"] in ("circle", "line", "fill"))
    key = {"circle": "circle-color", "line": "line-color", "fill": "fill-color"}[layer["type"]]
    expr = layer["paint"][key]
    gdf = gpd.read_parquet(mc.PUBLISH / mc.coll_path(cid) / Path(coll["assets"]["data"]["href"]).name)
    gdf = gdf[gdf.geometry.notna() & ~gdf.geometry.is_empty]
    cols = [c for c in gdf.columns if c != "geometry"]
    gdf["_c"] = [th.colour_for(expr, dict(zip(cols, row))) for row in gdf[cols].itertuples(index=False)]
    minx, miny, maxx, maxy = map(float, window.split(","))
    fig = plt.figure(figsize=(6, 4), dpi=150, facecolor=th.BACKGROUND)
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_facecolor(th.BACKGROUND)
    th.land().plot(ax=ax, color="#f6f4ef", edgecolor="#c9c4b8", linewidth=0.2)
    # A collection can hold both (an admin-area collection with a few point incidents), so
    # fill the polygons it has and dot every row. representative_point() returns a point as itself.
    polys = gdf[gdf.geometry.geom_type.isin(("Polygon", "MultiPolygon"))]
    if not polys.empty:
        polys.plot(ax=ax, color=polys["_c"], linewidth=0)
    pts = gdf.geometry.representative_point()
    ax.scatter(pts.x, pts.y, s=marker, c=gdf["_c"], linewidths=0.3, edgecolors="#33333388", zorder=3)
    # Frame to 3:2 on the ground: a degree of longitude is cos(lat) as long as a degree of latitude.
    k = math.cos(math.radians((miny + maxy) / 2))
    w, h = (maxx - minx) * k, maxy - miny
    if w / h > 1.5:
        cy = (miny + maxy) / 2
        miny, maxy = cy - w / 3, cy + w / 3
    else:
        cx = (minx + maxx) / 2
        minx, maxx = cx - h * 0.75 / k, cx + h * 0.75 / k
    ax.set_xlim(minx, maxx)
    ax.set_ylim(miny, maxy)
    ax.set_aspect("auto")
    ax.set_axis_off()
    out = coll_dir / "thumbnail.png"
    fig.savefig(out, dpi=150, facecolor=fig.get_facecolor())
    plt.close(fig)
    mc.log(cid, f"wrote {out} ({out.stat().st_size // 1024} KB)")
