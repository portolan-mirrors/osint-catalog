#!/usr/bin/env python3
"""Tile-quality gates for every PMTiles archive the catalog declares.

docs/BUILDER_BRIEF.md, section "Tiles": "tests/test_tiles.py asserts that no
tile exceeds 500 KB compressed, and that a collection under 50,000 points
keeps all of them at z0."

The numbers come from `tylertoo stats --json --layers`, read the same way
osintcommon.tylertoo() reads them (osintcommon.run() with osintcommon.BIN),
plus `--layers` for the per-zoom, per-layer feature counts the point-count
assertion needs. osintcommon.tile_stats() is a cache wrapper around a
builder's own tiling run and is not a fit here: this gate reads an already
built PMTiles archive, it does not tile one.

Needs the registry (tools/sources.json, tools/sources.d/*.json) and a built
catalog/<group>/<id>/collection.json naming a pmtiles asset, plus the
PMTiles bytes themselves under staging/publish/ (osintcommon.publish_dir()).
With none built yet, both checks below skip.

Run: python3 -m pytest tests/test_tiles.py
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))

import pytest  # noqa: E402

import osintcommon  # noqa: E402

MAX_TILE_BYTES = 500 * 1024
SMALL_POINT_LIMIT = 50_000
POINT_GEOMETRIES = {"Point", "MultiPoint"}


def _built_pmtiles() -> list[tuple[str, Path, int | None]]:
    """(collection id, pmtiles path, row_count) for every collection.json that
    declares a pmtiles asset whose bytes exist on disk.

    row_count is the `table:row_count` of the collection's data asset, or
    None when the collection has no data asset to read one from.
    """
    found = []
    for t in osintcommon.registry()["collections"]:
        cid = t["id"]
        coll_json = osintcommon.catalog_dir(cid) / "collection.json"
        if not coll_json.exists():
            continue
        coll = json.loads(coll_json.read_text())
        assets = coll.get("assets", {})
        pm_asset = assets.get("pmtiles")
        if not pm_asset:
            continue
        pmtiles_path = osintcommon.catalog_dir(cid) / Path(pm_asset["href"]).name
        if not pmtiles_path.exists():
            continue
        row_count = assets.get("data", {}).get("table:row_count")
        found.append((cid, pmtiles_path, row_count))
    return found


def _stats(pmtiles_path: Path) -> dict:
    """`tylertoo stats --json --layers`, parsed. Same run()/BIN pattern as
    osintcommon.tylertoo(), with --layers added for per-zoom feature counts.
    """
    result = osintcommon.run(
        [osintcommon.BIN / "tylertoo", "stats", "--json", "--layers", pmtiles_path]
    )
    return json.loads(result.stdout)


BUILT = _built_pmtiles()


def test_no_tile_exceeds_500kb():
    """No tile in any built PMTiles archive exceeds the 500 KB compressed budget."""
    if not BUILT:
        pytest.skip("No PMTiles archive is built yet. Nothing to check.")
    failures = []
    for cid, pmtiles_path, _ in BUILT:
        stats = _stats(pmtiles_path)
        worst = max(stats["per_zoom"], key=lambda z: z["max_bytes"])
        if worst["max_bytes"] > MAX_TILE_BYTES:
            failures.append(
                f"{cid}: zoom {worst['z']} has a tile of {worst['max_bytes']} bytes, "
                f"over the {MAX_TILE_BYTES} byte budget"
            )
    assert not failures, "Tiles over the 500 KB budget:\n" + "\n".join(failures)


def test_small_point_collections_keep_all_points_at_z0():
    """A point collection under 50,000 features keeps every point visible at z0."""
    if not BUILT:
        pytest.skip("No PMTiles archive is built yet. Nothing to check.")
    checked = 0
    failures = []
    for cid, pmtiles_path, row_count in BUILT:
        stats = _stats(pmtiles_path)
        z0_layers = [ly for ly in stats.get("per_layer", []) if ly["z"] == 0]
        point_layers = [
            ly for ly in z0_layers
            if POINT_GEOMETRIES & set(ly.get("geometry_types", {}))
        ]
        if not point_layers:
            continue  # not a point collection at z0
        if row_count is None:
            continue  # no table:row_count to compare against
        if row_count >= SMALL_POINT_LIMIT:
            continue  # at or above the threshold this assertion covers
        checked += 1
        z0_count = sum(ly["feature_count"] for ly in point_layers)
        if z0_count != row_count:
            failures.append(
                f"{cid}: z0 keeps {z0_count} of {row_count} point(s), not all of them"
            )
    if checked == 0:
        pytest.skip("No point collection under 50,000 features is built yet.")
    assert not failures, "Small point collections missing points at z0:\n" + "\n".join(failures)
