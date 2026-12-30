#!/usr/bin/env python3
"""Catalog-wide integrity and publish-boundary rules.

The other gates each check one property of one kind of file. This one walks the
whole catalog and checks the properties that only hold across it:

- Every registry entry (tools/sources.json, tools/sources.d/*.json) has a
  valid `mode` and a valid `license_class`. This needs no build, so it runs
  even before the first collection exists.
- Every asset's recorded `file:size` and `file:checksum` match the bytes on
  disk. A stale checksum publishes metadata that describes a file the bucket
  does not have.
- No relative asset href points at a source format. Original downloads are
  linked at their upstream URL (absolute href, `source` role), never rehosted,
  so a relative `.zip`, `.csv` or `.gpkg` href is a leak of the rule.
- A `source`-role asset must be an absolute http(s) URL (the upstream copy).
- A `mirror` or `slice` collection with geometry carries at least three styles
  and exactly one default. A `reference` or `link-only` collection, and a
  `mirror`/`slice` collection with no geometry column, carries none
  (AGENTS.md "Three collection modes").
- A `reference` or `link-only` collection carries no data asset and no
  PMTiles asset. A `mirror` or `slice` collection carries a data asset.
- Every collection's license matches its entry in tools/sources.json, and its
  keywords carry the license-class keyword the registry says it should
  (osintcommon.license_keyword).
- Every collection carries the link set its mode requires: `slice` needs
  `derived_from`; `reference` needs `related` and `via`; `link-only` needs
  `via`, `license` and `related` (AGENTS.md "Three collection modes",
  docs/BUILDER_BRIEF.md "link-only and reference collections").
- No data file sits inside `catalog/`. Data is staged outside it and uploaded
  separately, so a `.parquet` under `catalog/` means someone moved a file to
  make it publish.
- Every collection is reachable: each one has a `child` link from its theme
  catalog, and each theme catalog has a `child` link from the root.
- Every `rel: "icon"` link resolves to a PNG that exists.

Needs the staged data on disk to check data checksums. Set CI_LIGHT=1 where the
bytes are not in the clone; the structural checks still run.

Run: python3 tests/test_boundary.py
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))

from publish import load_config  # noqa: E402
import osintcommon  # noqa: E402

REGISTRY = {t["id"]: t for t in osintcommon.registry()["collections"]}
# A derived collection (all-conflict-events: "derived": true, "group": null)
# pins no static license in the registry. AGENTS.md "Licenses": it takes the
# most restrictive class of its inputs, computed by the builder, so there is
# nothing here to compare a built collection.json against.
LICENSES = {cid: t.get("license") for cid, t in REGISTRY.items()}

config = load_config()
CAT = ROOT / config["publish_dir"]
PUB = (ROOT / config["data_dir"]).resolve() if config.get("data_dir") else None
CI_LIGHT = os.environ.get("CI_LIGHT") == "1"

# Source formats, by suffix and nothing else. A path rule widens on its own as
# the catalog grows; this does not.
FORBIDDEN = re.compile(r"\.(xlsx|xls|zip|gpkg|shp|csv|txt|geojson)$", re.I)
DATA_SUFFIXES = (".parquet", ".pmtiles", ".tif")

problems: list[str] = []

# --- Registry-wide checks. These read tools/sources.json and
# tools/sources.d/*.json only, so they run before the first builder has run.
# osintcommon.mode() and osintcommon.license_class() both raise ValueError on
# a value outside the five license classes or four modes; a bad entry in the
# registry is a problem on its own, build or no build.
for cid in REGISTRY:
    try:
        osintcommon.mode(cid)
    except ValueError as exc:
        problems.append(str(exc))
    try:
        osintcommon.license_class(cid)
    except ValueError as exc:
        problems.append(str(exc))

if problems:
    print("\n".join(f"error  {p}" for p in problems))
    raise SystemExit(1)
print(f"OK: {len(REGISTRY)} registry entr{'y' if len(REGISTRY) == 1 else 'ies'} "
      "have a valid mode and license_class")

# catalog/ is generated: a collection.json does not exist until its builder has
# run. No collection is "nothing built yet", not a failure; every check below
# needs a built collection to read.
collections = sorted(CAT.rglob("collection.json")) if CAT.exists() else []

# Every built collection carries `osint:mode`, and it must agree with the
# registry. tools/make_catalog.py writes the field, and a builder does not, so
# a collection rebuilt without make_catalog.py loses it. The scheduled refresh
# runs a builder, and it published a collection with no `osint:mode` until
# tools/refresh.py ran make_catalog.py too.
mode_problems: list[str] = []
for coll in collections:
    data = json.loads(coll.read_text())
    cid = str(coll.parent.name)
    if cid not in REGISTRY:
        continue
    found = data.get("osint:mode")
    wanted = osintcommon.mode(cid)
    if found is None:
        mode_problems.append(
            f"{coll.relative_to(ROOT)}: no `osint:mode`. Run tools/make_catalog.py")
    elif found != wanted:
        mode_problems.append(
            f"{coll.relative_to(ROOT)}: `osint:mode` is '{found}', "
            f"and the registry says '{wanted}'")

if mode_problems:
    print("\n".join(f"error  {p}" for p in mode_problems))
    raise SystemExit(1)
if collections:
    print(f"OK: {len(collections)} collection(s) carry the registry's osint:mode")
if not collections:
    print("skip: no catalog/<group>/<id>/collection.json yet; nothing built")
    raise SystemExit(0)


def checksum(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return "1220" + h.hexdigest()


def asset_path(coll_json: Path, href: str, cid: str) -> Path:
    """Where an asset's bytes live: beside collection.json, or in the staging tree.

    The staging tree mirrors the catalog tree, because tools/upload_data.py keys
    every object by its path relative to data_dir. So a collection in a group
    stages at staging/publish/<group>/<id>/, which is what
    osintcommon.publish_dir returns. Deriving the path from collection.json's own
    position keeps the gate correct for a collection with no group, which stages
    at the root.
    """
    if href.endswith(DATA_SUFFIXES) and PUB:
        return PUB / coll_json.parent.relative_to(CAT) / Path(href).name
    return coll_json.parent / href


# A `reference` or `link-only` collection has no data, so it carries no style
# and no PMTiles asset either (AGENTS.md "Three collection modes"). A
# `mirror`/`slice` collection whose registry entry has no geometry column
# (e.g. gur-vessels until a re-scrape finds positions) is the same: nothing
# to tile, nothing to paint.
REQUIRED_RELS = {
    "slice": {"derived_from"},
    "reference": {"related", "via"},
    "link-only": {"via", "license", "related"},
}

rows_total = 0
skipped = 0
print(f"{'collection':<46} {'rows':>9} {'styles':>6} {'assets':>6}  status")

for cp in collections:
    coll = json.loads(cp.read_text())
    full_id = coll["id"]  # "<group>/<id>"
    cid = full_id.split("/")[-1]
    local: list[str] = []

    reg = REGISTRY.get(cid)
    if reg is None:
        problems.append(f"{full_id}: not in tools/sources.json or tools/sources.d/*.json")
        continue

    collection_mode = reg.get("mode")
    has_data_flag = osintcommon.has_data(cid)
    tabular = reg.get("geometry") == "none"
    unstyled = not has_data_flag or tabular

    styles = [k for k, v in coll["assets"].items() if "style" in v.get("roles", [])]
    defaults = [k for k, v in coll["assets"].items() if "default" in v.get("roles", [])]
    if not unstyled:
        if len(styles) < 3:
            local.append(f"only {len(styles)} style(s); the catalog floor is 3")
        if len(defaults) != 1:
            local.append(f"{len(defaults)} default styles, need exactly 1")
    elif styles:
        local.append(f"mode {collection_mode} (geometry={reg.get('geometry')!r}) "
                     f"has {len(styles)} style asset(s), should have none")

    has_data_asset = "data" in coll["assets"]
    has_pmtiles_asset = any(str(v.get("type", "")).endswith("pmtiles")
                            for v in coll["assets"].values())
    if has_data_flag:
        if not has_data_asset:
            local.append(f"mode {collection_mode} carries data, but has no data asset")
    else:
        if has_data_asset:
            local.append(f"mode {collection_mode} must carry no data asset")
        if has_pmtiles_asset:
            local.append(f"mode {collection_mode} must carry no PMTiles asset")

    want = LICENSES.get(cid)
    if want is not None and coll.get("license") != want:
        local.append(f"license is {coll.get('license')}, registry says {want}")

    want_keyword = osintcommon.license_keyword(cid)
    if want_keyword not in coll.get("keywords", []):
        local.append(f"keywords are missing {want_keyword}")

    rels = {link.get("rel") for link in coll.get("links", [])}
    missing_rels = REQUIRED_RELS.get(collection_mode, set()) - rels
    if missing_rels:
        local.append(f"mode {collection_mode} is missing link(s) with rel "
                     f"{sorted(missing_rels)}")

    for key, asset in coll["assets"].items():
        href = asset.get("href", "")
        absolute = href.startswith(("http://", "https://"))
        if FORBIDDEN.search(href) and not absolute:
            local.append(f"{key}: relative href points at a source format ({href})")
        if "source" in asset.get("roles", []) and not absolute:
            local.append(f"{key}: source-role asset is not an upstream URL ({href})")
        if absolute:
            continue
        if "file:checksum" not in asset:
            continue
        path = asset_path(cp, href, cid)
        if not path.exists():
            if CI_LIGHT and href.endswith(DATA_SUFFIXES):
                skipped += 1
            else:
                local.append(f"{key}: {path.name} does not exist")
            continue
        if checksum(path) != asset["file:checksum"]:
            local.append(f"{key}: checksum does not match {path.name}")
        elif path.stat().st_size != asset.get("file:size"):
            local.append(f"{key}: file:size does not match {path.name}")

    for link in coll.get("links", []):
        if link.get("rel") != "icon":
            continue
        if link.get("type") != "image/png":
            local.append(f"icon link type is {link.get('type')}, not image/png")
        if not (cp.parent / link["href"]).resolve().exists():
            local.append(f"icon link -> {link['href']} does not exist")

    rows_total += coll.get("table:row_count") or 0
    status = "OK" if not local else "; ".join(local)
    print(f"{full_id:<46} {coll.get('table:row_count', 0):>9,} "
          f"{len(styles):>6} {len(coll['assets']):>6}  {status}")
    problems += [f"{full_id}: {m}" for m in local]

# Every collection reachable from the root: through exactly one theme
# catalog, or (AGENTS.md "Catalog shape") directly, for the one registry
# entry with no group, the featured all-conflict-events. coll_path() docs
# this: "The root holds it as a `child`, which the Portolan spec requires
# of a structural link (rashid PTL-LNK-006)." A root "child" link can
# therefore point straight at a collection.json, not only at a theme
# catalog.json; count that case as reached rather than as an orphan.
root = json.loads((CAT / "catalog.json").read_text())
theme_links = [link for link in root["links"] if link["rel"] == "child"]
reachable: set[str] = set()
for link in theme_links:
    sub_path = (CAT / link["href"]).resolve()
    if not sub_path.exists():
        problems.append(f"catalog.json: child -> {link['href']} does not exist")
        continue
    if sub_path.name == "collection.json":
        reachable.add(sub_path.as_posix())
        continue
    sub = json.loads(sub_path.read_text())
    for child in (c for c in sub["links"] if c["rel"] == "child"):
        target = (sub_path.parent / child["href"]).resolve()
        if not target.exists():
            problems.append(f"{sub['id']}: child -> {child['href']} does not exist")
        else:
            reachable.add(target.as_posix())

found = {c.resolve().as_posix() for c in collections}
for orphan in sorted(found - reachable):
    problems.append(f"{Path(orphan).parent.name}: no group catalog links to it")
for ghost in sorted(reachable - found):
    problems.append(f"{ghost}: linked as a child but is not a collection")

stray = [p for p in CAT.rglob("*")
         if p.is_file() and p.suffix.lower() in {".parquet", ".pmtiles", ".xlsx", ".zip"}]
if stray:
    problems.append("data files inside the published directory: "
                    + ", ".join(str(p.relative_to(ROOT)) for p in stray))

print(f"\n{len(collections)} collection(s) in {len(theme_links)} subcatalog(s), "
      f"{rows_total:,} rows")
if skipped:
    print(f"note   {skipped} data checksum(s) not checked: CI_LIGHT is set")

if problems:
    print("\n" + "\n".join(f"error  {p}" for p in problems))
    raise SystemExit(1)
print("OK: catalog integrity and publish boundary hold")
