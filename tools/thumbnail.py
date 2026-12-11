#!/usr/bin/env python3
"""Colour helpers, and a matplotlib fallback renderer.

NOT the thumbnail path. tools/thumbnail_render.py draws every published
thumbnail with chiitiler, which runs the real MapLibre style over the
collection's own PMTiles and over the Protomaps basemap. A matplotlib
render carries no basemap, and a point size is only an approximation.

This file stays because tools/style_sheet.py imports `colour_for` and
`land` from it, and because a machine with no working Node still gets an
image from it. Do not run its main() to refresh a published thumbnail. It
will overwrite a chiitiler render with a worse one.

Render a collection's thumbnail from its own default style.

    python3 tools/thumbnail.py <collection-id> [--window minx,miny,maxx,maxy]

Reads the default style, takes the colour expression of its first circle,
line or fill layer, and colours every feature in the published GeoParquet
by it, over Natural Earth 1:50m land. The image therefore agrees with the
legend that a browser derives from the same expression.

This is a matplotlib render and not MapLibre. There is no basemap, and a
point size is an approximation.

Ported from the sibling maritime-data-catalog, with 3 changes that this
catalog needs:

- The window defaults to the collection's own bbox. The sibling defaults
  to the whole world, because its collections are global. This catalog
  holds regional collections, and Gaza is 1 dot in a world window.
- A large collection is sampled. firms-conflict-fires holds 7.2 million
  rows, and the colour loop runs once a row in Python.
- A date value becomes a string before it meets a `match`. The tiles hold
  a date as a string, so a style matches a date with a string. A Python
  date object never equals one.

Output: catalog/<group>/<id>/thumbnail.png, 3:2 to match the browser card.
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import sys
import zipfile
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import duckdb  # noqa: E402
import geopandas as gpd  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))
import osintcommon as mc  # noqa: E402

LAND_ZIP = mc.TOOLS / ".cache" / "ne_land.zip"
LAND_URL = "https://naciscdn.org/naturalearth/50m/physical/ne_50m_land.zip"
DEFAULT_MAX_ROWS = 400_000


def land() -> gpd.GeoDataFrame:
    if not LAND_ZIP.exists():
        import urllib.request
        LAND_ZIP.parent.mkdir(parents=True, exist_ok=True)
        urllib.request.urlretrieve(LAND_URL, LAND_ZIP)
    with zipfile.ZipFile(LAND_ZIP) as z:
        name = next(n for n in z.namelist() if n.endswith(".shp"))
    return gpd.read_file(f"zip://{LAND_ZIP}!{name}")


def colour_for(expr, props: dict) -> str:
    """Evaluate the subset of MapLibre expressions that the styles use."""
    if isinstance(expr, str):
        return expr
    op = expr[0]
    if op == "match":
        value = getter(expr[1], props)
        pairs = expr[2:-1]
        for i in range(0, len(pairs), 2):
            keys = pairs[i] if isinstance(pairs[i], list) else [pairs[i]]
            if value in keys:
                return pairs[i + 1]
        return expr[-1]
    if op == "step" and expr[1] == ["zoom"]:
        return colour_for(expr[-1], props)
    if op == "step":
        value = getter(expr[1], props)
        out = expr[2]
        if value is None:
            return out
        for i in range(3, len(expr) - 1, 2):
            if value >= expr[i]:
                out = expr[i + 1]
        return out
    if op == "interpolate":
        # Take the middle stop. A thumbnail shows the palette, and an exact
        # interpolation adds nothing at this size.
        stops = expr[3:]
        colours = [s for s in stops[1::2] if isinstance(s, str)]
        return colours[len(colours) // 2] if colours else "#888888"
    if op == "case":
        return expr[-1] if isinstance(expr[-1], str) else "#888888"
    return "#888888"


def getter(g, props):
    if isinstance(g, list):
        if g[0] == "get":
            v = props.get(g[1])
            # The tiles hold a date as a string, so a style matches it with a
            # string. Compare like the map does.
            if isinstance(v, (dt.date, dt.datetime)):
                return v.isoformat()[:10]
            return v
        if g[0] == "coalesce":
            for x in g[1:]:
                v = getter(x, props)
                if v is not None:
                    return v
            return None
        if g[0] in ("to-number", "number"):
            v = getter(g[1], props)
            try:
                return float(v)
            except (TypeError, ValueError):
                return None
        if g[0] == "sqrt":
            v = getter(g[1], props)
            try:
                return float(v) ** 0.5
            except (TypeError, ValueError):
                return None
        return None
    return g


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("collection")
    ap.add_argument("--window", default=None,
                    help="minx,miny,maxx,maxy. Default: the collection's bbox.")
    ap.add_argument("--size", type=float, default=1.2, help="point size")
    ap.add_argument("--line-width", type=float, default=0.5)
    ap.add_argument("--max-rows", type=int, default=DEFAULT_MAX_ROWS)
    args = ap.parse_args()

    cid = args.collection if "/" in args.collection else mc.coll_path(args.collection)
    short = cid.split("/")[-1]

    coll = json.loads((mc.CATALOG / cid / "collection.json").read_text())
    default = next((a for a in coll["assets"].values()
                    if "default" in a.get("roles", [])), None)
    if default is None:
        raise SystemExit(f"{cid}: no default style, so there is nothing to render")
    style = json.loads((mc.CATALOG / cid / default["href"]).read_text())
    layer = next(lyr for lyr in style["layers"]
                 if lyr["type"] in ("circle", "line", "fill"))
    key = {"circle": "circle-color", "line": "line-color",
           "fill": "fill-color"}[layer["type"]]
    expr = layer["paint"][key]

    data = mc.PUBLISH / cid / Path(coll["assets"]["data"]["href"]).name
    total = duckdb.connect().execute(
        f"SELECT count(*) FROM read_parquet('{data}')").fetchone()[0]
    if total > args.max_rows:
        # Sample with a fixed seed, so a rerun draws the same picture.
        con = duckdb.connect()
        con.execute("INSTALL spatial; LOAD spatial;")
        frac = 100.0 * args.max_rows / total
        tmp = mc.tmp_dir(short) / f"{short}-thumb-sample.parquet"
        tmp.parent.mkdir(parents=True, exist_ok=True)
        con.execute(f"COPY (SELECT * FROM read_parquet('{data}') "
                     f"USING SAMPLE {frac} PERCENT (bernoulli, 42)) "
                     f"TO '{tmp}' (FORMAT parquet)")
        con.close()
        gdf = gpd.read_parquet(tmp)
        print(f"sampled {len(gdf):,} of {total:,} rows for the render")
    else:
        gdf = gpd.read_parquet(data)
    gdf = gdf[gdf.geometry.notna() & ~gdf.geometry.is_empty]

    cols = [c for c in gdf.columns if c != "geometry"]
    gdf["_c"] = [colour_for(expr, dict(zip(cols, row)))
                 for row in gdf[cols].itertuples(index=False)]

    if args.window:
        minx, miny, maxx, maxy = map(float, args.window.split(","))
    else:
        minx, miny, maxx, maxy = coll["extent"]["spatial"]["bbox"][0]
        padx = max((maxx - minx) * 0.12, 0.4)
        pady = max((maxy - miny) * 0.12, 0.4)
        minx, miny, maxx, maxy = minx - padx, miny - pady, maxx + padx, maxy + pady

    fig = plt.figure(figsize=(6, 4), dpi=150, facecolor="#dfe6ec")
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_facecolor("#dfe6ec")
    land().plot(ax=ax, color="#f6f4ef", edgecolor="#c9c4b8", linewidth=0.2)
    gtype = gdf.geometry.geom_type.iloc[0] if len(gdf) else "Point"
    if "Line" in gtype:
        gdf.plot(ax=ax, color=gdf["_c"], linewidth=args.line_width)
    elif "Polygon" in gtype:
        gdf.plot(ax=ax, color=gdf["_c"], linewidth=0)
    else:
        gdf.plot(ax=ax, color=gdf["_c"], markersize=args.size, linewidth=0)

    # Hold the browser card's 3:2 shape.
    w, h = maxx - minx, maxy - miny
    if w / h > 1.5:
        cy = (miny + maxy) / 2
        miny, maxy = cy - w / 3, cy + w / 3
    else:
        cx = (minx + maxx) / 2
        minx, maxx = cx - h * 0.75, cx + h * 0.75
    ax.set_xlim(minx, maxx)
    ax.set_ylim(miny, maxy)
    ax.set_axis_off()
    out = mc.CATALOG / cid / "thumbnail.png"
    fig.savefig(out, dpi=150, facecolor=fig.get_facecolor())
    print(f"wrote {out} ({out.stat().st_size // 1024} KB) from {default['href']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
