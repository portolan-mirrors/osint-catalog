#!/usr/bin/env python3
"""Every style class has to exist in the data, and every style must parse.

The browser derives a legend only from a `match` or `step` expression in the
`circle-color` or `fill-color` of a style's layers. This gate reads every
style of every collection, finds those expressions, and counts the rows each
branch would colour in the built GeoParquet:

- a `match` branch that no row holds fails (legend lists a phantom class);
- a populated value that no branch covers is reported as a note (it renders
  in the fallback colour, which is sometimes intended, e.g. "other");
- a `step` band with no rows fails.

Structural checks (version 8, every pmtiles source pointing at one of the
collection's own tilesets, a source-layer that one of them carries) run
always.

Which collections should carry styles at all comes from the registry, not
from a STAC key alone (AGENTS.md "Three collection modes"):

- `reference` and `link-only` collections (osintcommon.has_data() is False)
  carry no data, so nothing to tile and nothing to paint: no style asset, no
  PMTiles asset.
- A `mirror` or `slice` collection whose registry entry has `geometry: none`
  (a plain table, no position column, e.g. gur-vessels until a re-scrape
  finds positions) is the same: nothing to tile, nothing to paint, so the
  floor of three styles does not apply.
- Every other `mirror`/`slice` collection ships at least three styles and
  exactly one default, and its legend values must exist in the data.

A collection.json may also carry an `osint:spatial` STAC keyword mirroring
the registry's `geometry` field. tools/make_catalog.py is still being
written and may not set it on every collection yet, so this gate treats a
missing key as unknown (a note, not a failure) and only raises when a
collection sets the key to something that disagrees with the registry.

Value checks need the built data under staging/publish/ and skip when it is
absent, as in CI. Run locally after every rebuild:

    python3 tests/test_styles.py
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import osintcommon  # noqa: E402

CATALOG = ROOT / "catalog"
PUBLISH = ROOT / "staging" / "publish"

REGISTRY = {t["id"]: t for t in osintcommon.registry()["collections"]}

errors: list[str] = []
notes: list[str] = []


def field_of(getter):
    if isinstance(getter, list):
        if getter[0] == "get":
            return getter[1]
        for sub in getter[1:]:
            f = field_of(sub)
            if f:
                return f
    return None


def coloured(style: dict):
    for layer in style.get("layers", []):
        key = {"circle": "circle-color", "fill": "fill-color", "line": "line-color"}.get(layer["type"])
        if not key:
            continue
        expr = layer.get("paint", {}).get(key)
        if isinstance(expr, list) and expr[0] in ("match", "step"):
            yield layer, expr


def sql_value(v):
    if isinstance(v, str):
        return "'" + v.replace("'", "''") + "'"
    return str(v)


def main() -> int:
    try:
        import duckdb
    except ImportError:
        duckdb = None
    con = duckdb.connect() if duckdb else None

    coll_paths = sorted(CATALOG.rglob("collection.json"))
    if not coll_paths:
        print("skip: no catalog/<group>/<id>/collection.json yet; nothing built")
        return 0

    for coll_path in coll_paths:
        coll = json.loads(coll_path.read_text())
        full_id = coll["id"]
        cid = full_id.split("/")[-1]
        reg = REGISTRY.get(cid)
        if reg is None:
            errors.append(f"{full_id}: not in tools/sources.json or tools/sources.d/*.json")
            continue

        has_data = osintcommon.has_data(cid)
        tabular = reg.get("geometry") == "none"

        spatial_key = coll.get("osint:spatial")
        if spatial_key is not None:
            key_says_none = spatial_key == "none"
            if key_says_none != tabular:
                errors.append(f"{full_id}: osint:spatial is {spatial_key!r}, but the "
                              f"registry geometry is {reg.get('geometry')!r}")
        else:
            notes.append(f"{full_id}: osint:spatial is not set yet")

        if not has_data:
            # reference / link-only (AGENTS.md "Three collection modes"): no
            # data, no tiles, no styles, ever.
            if "data" in coll["assets"]:
                errors.append(f"{full_id}: mode {reg.get('mode')} has no data, but has a data asset")
            if any("style" in v.get("roles", []) for v in coll["assets"].values()):
                errors.append(f"{full_id}: mode {reg.get('mode')} has no data, but has style assets")
            if any(str(v.get("type", "")).endswith("pmtiles") for v in coll["assets"].values()):
                errors.append(f"{full_id}: mode {reg.get('mode')} has no data, but has a PMTiles asset")
            continue

        if tabular:
            # A non-spatial table (mirror/slice with no geometry column):
            # nothing to tile, nothing to paint. The floor of three styles
            # does not apply.
            if "data" not in coll["assets"]:
                errors.append(f"{full_id}: has data, but no data asset")
            if any("style" in v.get("roles", []) for v in coll["assets"].values()):
                errors.append(f"{full_id}: geometry is none but it has style assets")
            if any(str(v.get("type", "")).endswith("pmtiles") for v in coll["assets"].values()):
                errors.append(f"{full_id}: geometry is none but it has a PMTiles asset")
            continue

        if "data" not in coll["assets"]:
            errors.append(f"{full_id}: has data and geometry, but no data asset")
            continue

        # A collection can publish more than one tileset. A line collection
        # (pipelines, frontlines) gets no legend from a line layer, so it may
        # tile a companion point layer as well, and its styles draw both: the
        # lines for the geography, the circles for the legend. Every PMTiles
        # asset of the collection is therefore a legitimate style source, and
        # every layer any of them carries a legitimate source-layer.
        tilesets = {Path(v["href"]).name: v.get("pmtiles:layers", [])
                    for v in coll["assets"].values()
                    if str(v.get("type", "")).endswith("pmtiles")}
        # The staging tree mirrors the catalog tree, so a collection's data
        # sits under its group. osintcommon.publish_dir() builds the same
        # path, and upload_data.py keys each object by its path below
        # staging/publish. A flat path here existed for no collection, so
        # the data.exists() test below always failed and every value check
        # was skipped. The loop variable coll_path shadows the helper of
        # the same name, so this calls it through the module.
        data = (PUBLISH / osintcommon.coll_path(cid)
                / Path(coll["assets"]["data"]["href"]).name)
        layers = sorted({ly for lys in tilesets.values() for ly in lys})
        pm_names = sorted(tilesets)
        style_assets = {k: v for k, v in coll["assets"].items() if "style" in v.get("roles", [])}
        if len(style_assets) < 3:
            errors.append(f"{full_id}: only {len(style_assets)} style(s); the catalog floor is 3")
        defaults = [k for k, v in style_assets.items() if "default" in v["roles"]]
        if len(defaults) != 1:
            errors.append(f"{full_id}: {len(defaults)} default styles, need exactly 1")

        for key, asset in style_assets.items():
            path = coll_path.parent / asset["href"]
            name = f"{full_id}/{asset['href']}"
            style = json.loads(path.read_text())
            if style.get("version") != 8:
                errors.append(f"{name}: version is not 8")
            for sname, src in style.get("sources", {}).items():
                if (src.get("type") == "vector"
                        and src.get("url") not in [f"pmtiles://../{n}" for n in pm_names]):
                    errors.append(f"{name}: source {sname} url {src.get('url')} is not one of "
                                  + ", ".join(f"pmtiles://../{n}" for n in pm_names))
            for layer in style.get("layers", []):
                sl = layer.get("source-layer")
                if sl and sl not in layers:
                    errors.append(f"{name}: source-layer {sl} is not in pmtiles:layers {layers}")

            if con is None or not data.exists():
                continue
            src = data.as_posix()
            described = con.execute(
                "SELECT column_name, column_type FROM "
                "(DESCRIBE SELECT * FROM read_parquet(?))", [src]).fetchall()
            columns = {r[0] for r in described}
            # A style reads a tile property, not the Parquet column. tylertoo
            # writes a DATE column into the tiles as a string, which a decode
            # of a built archive confirms: sensor_date arrives as VARCHAR
            # holding '2022-04-25'. A style must therefore match a date with a
            # JSON string, because JSON has no date. DuckDB returns a Python
            # date object for the same column, and a string never equals it, so
            # every date style failed this check and every row looked like a
            # fallback. Read such a column as text to match the tile.
            as_text = {r[0] for r in described
                       if any(k in r[1].upper()
                              for k in ("DATE", "TIMESTAMP", "TIME"))}
            for layer, expr in coloured(style):
                field = field_of(expr[1])
                if field is None:
                    continue
                # A style that paints by a property the data does not hold
                # draws every feature in its fallback colour, so the map looks
                # blank or flat. This used to raise a DuckDB binder error that
                # ended the whole run, and every collection after the bad one
                # went unchecked. Report it and carry on.
                if field not in columns:
                    errors.append(
                        f"{name} [{layer['id']}]: paints by {field!r}, which is "
                        f"not a column of the data. Every feature would take "
                        f"the fallback colour. Columns: {sorted(columns)}")
                    continue
                flt = ""
                if layer.get("filter") and layer["filter"][0] == "match" and field_of(layer["filter"][1]):
                    ff = field_of(layer["filter"][1])
                    vals = layer["filter"][2] if isinstance(layer["filter"][2], list) else [layer["filter"][2]]
                    flt = f' AND "{ff}" IN ({", ".join(sql_value(v) for v in vals)})'
                if expr[0] == "match":
                    pairs = expr[2:-1]
                    branches = []
                    for i in range(0, len(pairs), 2):
                        branches += pairs[i] if isinstance(pairs[i], list) else [pairs[i]]
                    sel = (f'CAST("{field}" AS VARCHAR)' if field in as_text
                           else f'"{field}"')
                    rows = con.execute(
                        f'SELECT {sel}, count(*) FROM read_parquet(?) WHERE TRUE{flt} GROUP BY 1', [src]
                    ).fetchall()
                    present = {r[0]: r[1] for r in rows}
                    missing = [b for b in branches if b not in present]
                    if missing:
                        errors.append(f"{name} [{layer['id']}]: match on {field} lists {missing}, which no row holds")
                    unmatched = {v: n for v, n in present.items() if v not in branches}
                    if unmatched:
                        notes.append(f"{name} [{layer['id']}]: {sum(unmatched.values())} row(s) fall back "
                                     f"({len(unmatched)} value(s), e.g. {list(unmatched)[:4]})")
                    print(f"OK   {name} [{layer['id']}]: match {field}, {len(branches)} branch(es)")
                else:
                    edges = [None, *expr[3::2], None]
                    counts = []
                    for lo, hi in zip(edges, edges[1:]):
                        where = ["TRUE"]
                        if lo is not None:
                            where.append(f'"{field}" >= {lo}')
                        if hi is not None:
                            where.append(f'"{field}" < {hi}')
                        counts.append(con.execute(
                            f"SELECT count(*) FROM read_parquet(?) WHERE {' AND '.join(where)}{flt}", [src]
                        ).fetchone()[0])
                    if any(n == 0 for n in counts[1:]):
                        errors.append(f"{name} [{layer['id']}]: step on {field} has an empty band: {counts}")
                    print(f"OK   {name} [{layer['id']}]: step {field}, bands {counts}")

    for n in notes:
        print(f"note   {n}")
    if errors:
        print("\n".join(f"error  {e}" for e in errors))
        return 1
    print("OK: every style parses and every legend class is populated")
    return 0


if __name__ == "__main__":
    sys.exit(main())
