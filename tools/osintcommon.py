"""Shared paths, provenance, links and STAC writing for every collection.

Every builder under tools/collections/ imports from here, so the facts that
must agree across the catalog (host provider, navigation links, checksum
format, the README skeleton) have one home. Edit them here, never in a
generated collection.json or README.md.

Unlike a single-publisher mirror, this catalog mixes sources with different
producers and different licenses (public domain, ODbL, CC BY, OGL, GDELT's
own terms, non-commercial terms, and terms the producer has granted no
license under at all). It also mixes collection modes: some data is
mirrored here, some is a filtered slice of an upstream Portolan catalog,
some is a reference pointer to an upstream catalog, and some is link-only
because the producer forbids mirroring. Every per-source fact (producer,
license, license class, mode, attribution, citation, source page) lives in
tools/sources.json and tools/sources.d/*.json, keyed by collection id, and is
read from there by write_collection() and write_readme().
"""
from __future__ import annotations

import contextlib
import datetime as dt
import gzip
import hashlib
import json
import re
import struct
import subprocess
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
TOOLS = ROOT / "tools"
SOURCES = ROOT / "sources"
PUBLISH = ROOT / "staging" / "publish"
TMP = ROOT / "staging" / "tmp"
CATALOG = ROOT / "catalog"
REGISTRY = TOOLS / "sources.json"
BIN = Path(sys.executable).parent

# --- Where things live -----------------------------------------------------
# The repository and bucket follow the portolan-mirrors convention used by the
# sibling catalogs (maritime-data-catalog, global-airports-catalog).
# Both exist and the catalog is published: data goes up with
# tools/upload_data.py --confirm, metadata with tools/publish.py --confirm or
# on merge to main.
REPO = "https://github.com/portolan-mirrors/osint-catalog"
PUBLIC_BASE = "https://data.source.coop/portolan-mirrors/osint-catalog"
HOSTING_PAGE = "https://source.coop/portolan-mirrors/osint-catalog"
BROWSER = "https://browser.portolan-sdi.org/#/external/"
ROOT_TITLE = "OSINT catalog"

PORTOLAN_SCHEMA = "https://schemas.portolan-sdi.org/portolan/v0.3.0/schema.json"
TABLE_EXT = "https://stac-extensions.github.io/table/v1.2.0/schema.json"
FILE_EXT = "https://stac-extensions.github.io/file/v2.1.0/schema.json"
WEB_MAP_LINKS_EXT = "https://stac-extensions.github.io/web-map-links/v1.3.0/schema.json"
STYLE_TYPE = "application/vnd.mapbox.style+json"
GLYPHS = "https://protomaps.github.io/basemaps-assets/fonts/{fontstack}/{range}.pbf"

HOST_PROVIDER = {
    "name": "Portolan Mirrors",
    "description": (
        "Republishes open-source-intelligence geodata (conflict and political-violence "
        "events, the GDELT event archive, the Russian shadow fleet and sanctions lists, "
        "satellite damage assessments, OSINT investigations, frontlines and conflict "
        "signals such as fires and air-raid alerts) as cloud-native GeoParquet, PMTiles "
        "and COGs with documentation and map styles, built so a reported event can be "
        "joined to any of it. Converts formats, makes geometry valid in CRS84 and "
        "renames columns to snake_case; derived columns are marked 'Derived.' in "
        "their descriptions."
    ),
    "roles": ["processor", "host"],
    "url": REPO,
}


# --- Small helpers -----------------------------------------------------------
def log(cid: str, msg: str) -> None:
    print(f"[{cid}] {msg}", flush=True)


def now_iso() -> str:
    return dt.datetime.now(dt.timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def checksum(path: Path) -> str:
    """file:checksum as a sha2-256 multihash, hex encoded."""
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return "1220" + h.hexdigest()


def snake(name: str) -> str:
    s = name.strip().lower()
    s = s.replace("%", "pct").replace("&", "and").replace("/", " ")
    s = re.sub(r"\(([^)]*)\)", r" \1 ", s)
    s = re.sub(r"[^a-z0-9]+", "_", s).strip("_")
    return re.sub(r"_+", "_", s)


def run(cmd: list[str], **kw) -> subprocess.CompletedProcess:
    p = subprocess.run([str(c) for c in cmd], capture_output=True, text=True, **kw)
    if p.returncode != 0:
        raise SystemExit(f"command failed ({p.returncode}): {' '.join(map(str, cmd))[:400]}\n{p.stderr[-3000:]}")
    return p


# Sent on every download, so a producer reading its logs can see who fetched the
# file and where the mirror lives. A builder that runs curl itself sends it too.
USER_AGENT = f"portolan-mirrors-osint-catalog (+{REPO})"


def download(url: str, dest: Path, *, force: bool = False, timeout: int = 600) -> Path:
    """Fetch url to dest with curl (follows redirects). Skips when present."""
    dest.parent.mkdir(parents=True, exist_ok=True)
    if dest.exists() and dest.stat().st_size > 0 and not force:
        return dest
    part = dest.with_suffix(dest.suffix + ".part")
    run(["curl", "-sSfL", "--retry", "3", "-m", str(timeout), "-A", USER_AGENT,
         "-o", part, url])
    part.rename(dest)
    return dest


# --- Registry ------------------------------------------------------------------
def registry() -> dict[str, Any]:
    """tools/sources.json plus one file per source under tools/sources.d/.

    sources.d/<name>.json holds {"collections": [...], "assessed_sources": [...]}
    (either key optional), so builders written in parallel never edit the
    same file. Collections are ordered by sources.json first, then file name.
    """
    reg = json.loads(REGISTRY.read_text())
    reg.setdefault("assessed_sources", [])
    for extra in sorted((TOOLS / "sources.d").glob("*.json")):
        d = json.loads(extra.read_text())
        reg["collections"] += d.get("collections", [])
        reg["assessed_sources"] += d.get("assessed_sources", [])
    return reg


def entry(collection_id: str) -> dict[str, Any]:
    for t in registry()["collections"]:
        if t["id"] == collection_id:
            return t
    raise KeyError(collection_id)


def groups() -> list[dict[str, Any]]:
    return registry()["groups"]


def group(slug_or_collection_id: str) -> dict[str, Any]:
    reg = registry()
    for g in reg["groups"]:
        if g["slug"] == slug_or_collection_id:
            return g
    for t in reg["collections"]:
        if t["id"] == slug_or_collection_id:
            return group(t["group"])
    raise KeyError(slug_or_collection_id)


def coll_path(collection_id: str) -> str:
    """Published path of a collection, which is also its STAC id.

    The path is `<group>/<id>` for a collection in a group subcatalog. A
    registry entry with no `group` sits directly under the root catalog, and
    its path is its id alone. This catalog holds one of those:
    `all-conflict-events`, the featured entry point (AGENTS.md "Catalog
    shape"). The root holds it as a `child`, which the Portolan spec requires
    of a structural link (rashid PTL-LNK-006).
    """
    g = entry(collection_id).get("group")
    return f"{g}/{collection_id}" if g else collection_id


def tile_stats(pmtiles: Path, build_fn, skip: bool) -> dict[str, Any]:
    """Run a builder's tile step, or reuse its cached stats.

    A real tile build returns stats (feature counts per zoom, tile sizes) that
    the generated docs quote. A --skip-tiles run used to substitute zeros,
    which then overwrote the real numbers in README/AGENTS. This helper caches
    the stats next to the PMTiles file on every real build, and a skip run
    loads the cache. No cache means the numbers cannot be known, so the tiles
    are rebuilt even when skip is requested.
    """
    cache = Path(str(pmtiles) + ".stats.json")
    if skip and pmtiles.exists() and cache.exists():
        return json.loads(cache.read_text())
    stats = build_fn()
    cache.write_text(json.dumps(stats, indent=1))
    return stats


def unbuilt_ref(collection_id: str, registry_file: str) -> str:
    """A reference to a collection that is not built yet.

    A relative link (`../<id>/README.md` etc.) 404s on GitHub, in the data
    browser and on the hosting page until that collection is actually built,
    so an unbuilt peer is named in plain text plus an absolute GitHub link to
    its registry entry, never by relative path. When the collection is built,
    switch the caller back to a relative link (e.g. `derived_common.input_link`
    or the collection's own `rel()` helper) — this function exists only to
    avoid a dangling relative link in the meantime.
    """
    url = f"{REPO}/blob/main/tools/sources.d/{registry_file}"
    return f"`{coll_path(collection_id)}` (not yet built; [registry entry]({url}))"


def catalog_dir(collection_id: str) -> Path:
    return CATALOG / coll_path(collection_id)


def publish_dir(collection_id: str) -> Path:
    return PUBLISH / coll_path(collection_id)


def tmp_dir(collection_id: str) -> Path:
    d = TMP / collection_id
    d.mkdir(parents=True, exist_ok=True)
    return d


def source_dir(collection_id: str) -> Path:
    d = SOURCES / entry(collection_id).get("source_cache", collection_id)
    d.mkdir(parents=True, exist_ok=True)
    return d


def coll_url(collection_id: str) -> str:
    return f"{PUBLIC_BASE}/{coll_path(collection_id)}"


def sibling_parquet(collection_path: str) -> str:
    """A read_parquet() source for another collection of this catalog.

    Takes a collection id or a published path, `<group>/<id>`.

    Prefers the staged file. A builder earlier in the same run may have just
    rewritten it, and a local file is faster than the network.

    Falls back to the published URL. staging/ holds no data in a fresh
    checkout, so a builder that reads only the staged file cannot run on a
    CI runner. The scheduled refresh runs on a fresh runner every time.

    A caller that may get a URL must load httpfs.
    """
    cid = collection_path.split("/")[-1]
    if "/" not in collection_path:
        # A bare id, as publish_dir() takes. Resolve its group.
        collection_path = coll_path(cid)
    local = PUBLISH / collection_path / f"{cid}.parquet"
    if local.exists():
        return local.as_posix()
    if (CATALOG / collection_path / "collection.json").exists():
        return f"{PUBLIC_BASE}/{collection_path}/{cid}.parquet"
    raise SystemExit(
        f"{collection_path} is neither staged at {local} nor published. "
        f"Build it first.")


def json_url(rel: str) -> str:
    return f"{PUBLIC_BASE}/{rel}"


def browser_url(rel: str) -> str:
    return BROWSER + json_url(rel).removeprefix("https://")


def icon_link(up: str, name: str, title: str) -> dict[str, Any]:
    return {"rel": "icon", "href": f"{up}_assets/icons/{name}.png",
            "type": "image/png", "title": title}


def navigation_links(rel_json: str, title: str) -> list[dict]:
    return [
        {"rel": "alternate", "href": browser_url(rel_json), "type": "text/html",
         "title": f"{title} in the Portolan data browser"},
        {"rel": "vcs", "href": REPO, "type": "text/html", "title": "Source repository"},
        {"rel": "issues", "href": f"{REPO}/issues", "type": "text/html",
         "title": "Issue tracker"},
        {"rel": "about", "href": HOSTING_PAGE, "type": "text/html",
         "title": "Hosting page on Source Cooperative"},
    ]


def nav_markdown(rel_json: str) -> str:
    return (
        f"[Open in data browser]({browser_url(rel_json)}) · "
        f"[Source repository]({REPO}) · "
        f"[Report a problem]({REPO}/issues) · "
        f"[Hosting repository]({HOSTING_PAGE})"
    )


# --- Slices of other Portolan catalogs --------------------------------------
# A `slice` collection (AGENTS.md "Three collection modes") re-derives its data from
# an upstream Portolan catalog that already publishes it (FIRMS, UNOSAT). The upstream
# STAC is the source of truth, so a builder reads it at build time instead of hardcoding
# a file list: a partitioned upstream such as FIRMS exposes one `item` link per
# `year=YYYY/` partition, and this helper hands the builder every such href to walk.
def upstream_collection(collection_url: str, *, dest: Path | None = None,
                        force: bool = False) -> dict[str, Any]:
    """Fetch an upstream Portolan collection.json and summarize it for a slice builder.

    `collection_url` is the upstream catalog's own collection.json. Returns a dict with:
      - "collection": the parsed collection.json
      - "id": the upstream collection's STAC id
      - "updated": the upstream collection's `updated` timestamp
      - "license": the upstream collection's `license`
      - "item_hrefs": the href of every link whose rel is "item"

    The builder does its own filtering and column work; this only fetches and parses
    the upstream metadata. Record `id` and `updated` in the slice's `processing_notes`,
    per AGENTS.md "Slices of other Portolan catalogs".
    """
    dest = dest or (TMP / "upstream" / f"{hashlib.sha256(collection_url.encode()).hexdigest()[:16]}.json")
    download(collection_url, dest, force=force)
    coll = json.loads(dest.read_text())
    item_hrefs = [link["href"] for link in coll.get("links", []) if link.get("rel") == "item"]
    return {
        "collection": coll,
        "id": coll.get("id"),
        "updated": coll.get("updated"),
        "license": coll.get("license"),
        "item_hrefs": item_hrefs,
    }


def derived_from_link(url: str, title: str) -> dict[str, Any]:
    """A `derived_from` STAC link to the upstream collection a `slice` collection reads."""
    return {"rel": "derived_from", "href": url, "type": "application/json", "title": title}


# --- PMTiles -----------------------------------------------------------------
def pmtiles_layers(path: Path) -> dict[str, list[str]]:
    """Vector layer name -> attribute names, read from a PMTiles v3 header."""
    with path.open("rb") as fh:
        header = fh.read(127)
        if header[:7] != b"PMTiles":
            raise ValueError(f"{path} is not PMTiles v3")
        meta_off, meta_len = struct.unpack("<QQ", header[24:40])
        compression = header[97]
        fh.seek(meta_off)
        raw = fh.read(meta_len)
    if compression == 2:
        raw = gzip.decompress(raw)
    meta = json.loads(raw)
    return {layer["id"]: sorted(layer.get("fields", {}).keys())
            for layer in meta.get("vector_layers", [])}


def geometry_kinds(parquet: Path) -> set[str]:
    """{'point'}, {'line'}, {'polygon'} or a mix, from the GeoParquet `geo` metadata.

    gpio writes `geometry_types` on every file this catalog publishes. A file without it
    returns an empty set, and the caller then adds no geometry-specific tiling flag.
    """
    import pyarrow.parquet as pq

    md = pq.read_schema(parquet).metadata or {}
    geo = json.loads(md.get(b"geo", b"{}") or b"{}")
    col = (geo.get("columns") or {}).get(geo.get("primary_column", "geometry"), {})
    out = set()
    for g in col.get("geometry_types") or []:
        g = g.lower()
        if "point" in g:
            out.add("point")
        elif "linestring" in g:
            out.add("line")
        elif "polygon" in g:
            out.add("polygon")
    return out


# Tiling defaults, by what the file holds. tylertoo thins coarse zooms twice over. It
# applies a per-level density budget, and a cell-winner grid. Both are meant for basemap
# layers that must stay legible under labels. A catalog layer is read on its own. A
# reader opening the world view wants to see where the data is, so this catalog thins
# only as far as the per-tile byte budget demands.
#
# - Points: the maintainer wants the maximum number of points visible at every zoom,
#   within a 500 KB compressed tile. Conflict events, GDELT events, GUR vessel positions,
#   UNOSAT damage points and air-raid alerts cluster hard around cities and front lines,
#   and a reader opening the world view wants to see those clusters.
#   `--no-density-drop` removes the per-level budget. A small `--point-thinning` cell
#   keeps near-duplicates apart only at sub-pixel distance. `--valve-scope tile` lets
#   each tile keep as much as its own 500 KB allows, rather than fading thinning across
#   neighbors; `--size-valve drop` is what enforces that per-tile budget. For small
#   collections (all of GUR, Bellingcat, UCDP Candidate), a builder passes
#   `extra=["--point-thinning", "0.25"]` and checks that every feature is present at z0.
# - Polygons: `--collapse --polygon-visibility 0` draws a sub-pixel polygon (a
#   harbour-scale damage footprint, a small admin polygon at low zoom) as its collapsed
#   point instead of dropping it. A builder whose polygons are degrees across at z0
#   passes its own flags to suppress this.
# - Lines: left alone. This catalog has few of them. tylertoo has no line-to-point
#   collapse.
# Each entry gives the flags to add, and the flags that mean the builder decides this
# itself.
TILING_DEFAULTS = {
    "point": {
        "flags": ["--no-density-drop", "--point-thinning", "0.5",
                  "--max-compressed-tile-size", "500K",
                  "--valve-scope", "tile", "--size-valve", "drop"],
        "overrides": ("--point-thinning", "--verbatim", "--cluster", "--no-density-drop",
                      "--max-compressed-tile-size", "--valve-scope", "--size-valve"),
    },
    "polygon": {
        "flags": ["--collapse", "--polygon-visibility", "0"],
        "overrides": ("--collapse", "--polygon-visibility"),
    },
}


def tylertoo(parquet: Path, pmtiles: Path, *, layer: str, name: str, description: str,
             attribution: str, include: list[str], extra: list[str] | None = None,
             max_zoom: str = "auto:12", memory: str = "1500MB") -> dict:
    """Tile one GeoParquet into PMTiles with tylertoo; returns stats + the command shown in docs."""
    spill = parquet.parent.parent / "spill"
    spill = TMP / "spill"
    spill.mkdir(parents=True, exist_ok=True)
    cmd = [cli("tylertoo"), "tiles", parquet, pmtiles, "--layer-name", layer,
           "--max-zoom", max_zoom, "--name", name, "--description", description,
           "--attribution", attribution, "--spill-dir", spill, "--memory-limit", memory, "-f"]
    extra = list(extra or [])
    kinds = geometry_kinds(parquet)
    # Add each default flag that `extra` does not already set. This used to
    # be all or nothing: 1 overriding flag in `extra` dropped the whole block
    # for that kind. So extra=["--point-thinning", "0.25"], which this
    # module's own comment invites, also dropped --no-density-drop,
    # --max-compressed-tile-size, --valve-scope and --size-valve. The tiles
    # then held 256 features at z0 instead of nearly all of them, and nothing
    # reported it. Compare flag by flag instead.
    for kind, spec in TILING_DEFAULTS.items():
        if kind not in kinds:
            continue
        flags = spec["flags"]
        i = 0
        while i < len(flags):
            flag = flags[i]
            # A flag either stands alone or takes 1 value. A value never
            # starts with 2 dashes.
            takes_value = i + 1 < len(flags) and not str(flags[i + 1]).startswith("--")
            if flag not in extra:
                cmd.append(flag)
                if takes_value:
                    cmd.append(flags[i + 1])
            i += 2 if takes_value else 1
    cmd += extra
    for p in include:
        cmd += ["--include-property", p]
    run(cmd)
    stats = json.loads(run([cli("tylertoo"), "stats", "--json", pmtiles]).stdout)
    zooms = [z["z"] for z in stats["per_zoom"]]
    by = {z["z"]: z for z in stats["per_zoom"]}
    shown = " ".join(str(c) if " " not in str(c) else f'"{c}"' for c in cmd)
    # cmd[0] is an absolute path, and its directory differs by machine. Show
    # the tool's name alone, so a published document names no local path.
    shown = (shown.replace(str(cmd[0]), Path(cmd[0]).name)
             .replace(str(parquet), parquet.name).replace(str(pmtiles), pmtiles.name)
             .replace(str(BIN) + "/", "").replace(str(spill), "<tmp dir>"))
    return {"zmin": min(zooms), "zmax": max(zooms), "command": shown,
            "z0_bytes": by[min(zooms)]["max_bytes"],
            "max_tile_bytes": max(z["max_bytes"] for z in stats["per_zoom"])}


def gpio_sort(unsorted: Path, out: Path, row_group_size: int = 16384) -> str:
    """Hilbert-sort, write GeoParquet 2.0 with a bbox covering column, zstd.

    GeoParquet 2.0 stores geometry as the Parquet GEOMETRY logical type, so
    readers prune row groups from the column-chunk bounding boxes; the bbox
    covering column stays for 1.x readers. Row groups of ~10k rows let a
    reader skip most of a file on a bbox filter.
    """
    run([cli("gpio"), "sort", "hilbert", "--add-bbox", "--geoparquet-version", "2.0",
         "--compression", "zstd", "--row-group-size", str(row_group_size), "--overwrite", unsorted, out])
    chk = subprocess.run([str(cli("gpio")), "check", "all", str(out)], capture_output=True, text=True)
    return " | ".join(line.strip() for line in chk.stdout.splitlines() if line.strip())[:600]


# --- Rasters: Cloud-Optimized GeoTIFF ----------------------------------------
# Some sibling catalogs build only vectors. This catalog may host rasters too (for
# example satellite-derived damage layers), and a raster asset in this catalog is
# always a COG.
COG_TYPE = "image/tiff; application=geotiff; profile=cloud-optimized"
RASTER_EXT = "https://stac-extensions.github.io/raster/v1.1.0/schema.json"
PROJ_EXT = "https://stac-extensions.github.io/projection/v1.1.0/schema.json"


def _bundled_proj_data() -> str | None:
    """rasterio's own PROJ database, when it ships one.

    The rasterio and rio-cogeo wheels bundle a newer PROJ than a conda GDAL
    install, and a conda environment exports PROJ_DATA pointing at the older
    database. PROJ then refuses to open it ("DATABASE.LAYOUT.VERSION.MINOR = 5
    whereas a number >= 6 is expected"), so every rasterio call fails while the
    GDAL command-line tools, which need the conda database, keep working. The
    two cannot share one PROJ_DATA, so rasterio gets its own.
    """
    try:
        import rasterio
    except ImportError:
        return None
    path = Path(rasterio.__file__).parent / "proj_data"
    return str(path) if (path / "proj.db").exists() else None


def rasterio_env() -> dict[str, str]:
    """os.environ with PROJ_DATA pointed at rasterio's bundled PROJ database."""
    import os

    env = dict(os.environ)
    bundled = _bundled_proj_data()
    if bundled:
        env["PROJ_DATA"] = bundled
        env.pop("PROJ_LIB", None)
    return env


@contextlib.contextmanager
def rasterio_proj():
    """Point this process's PROJ at rasterio's bundled database, then put it back.

    Wrap in-process rasterio work in this; GDAL command-line calls outside it
    keep the environment's own PROJ_DATA. See _bundled_proj_data.
    """
    import os

    bundled = _bundled_proj_data()
    if not bundled:
        yield
        return
    previous = os.environ.get("PROJ_DATA")
    os.environ["PROJ_DATA"] = bundled
    try:
        yield
    finally:
        if previous is None:
            os.environ.pop("PROJ_DATA", None)
        else:
            os.environ["PROJ_DATA"] = previous


def have(tool: str) -> bool:
    """True when `tool` is on PATH (or beside the interpreter)."""
    import shutil

    return bool(shutil.which(tool) or shutil.which(str(BIN / tool)))


def cli(tool: str) -> Path:
    """Path to a command-line tool that a builder runs.

    Prefers the copy beside the interpreter, which is where a local
    environment installs it. Falls back to PATH, so a job can install a CLI
    in a separate environment and keep the library environment clean. have()
    already accepts either place, and every call site used to accept only the
    first, so have(tool) could report true while the call failed.
    """
    import shutil

    beside = BIN / tool
    if beside.exists():
        return beside
    found = shutil.which(tool)
    if found:
        return Path(found)
    raise SystemExit(
        f"{tool} is not beside the interpreter ({beside}) and not on PATH.")


def cog(src: Path, out: Path, *, overwrite: bool = True, extra: list[str] | None = None) -> str:
    """Convert a GeoTIFF to a Cloud-Optimized GeoTIFF. Returns the command that was run.

    Prefers `rio cogeo create` (rio-cogeo), which writes the COG with internal
    overviews and validates the layout; falls back to GDAL's own COG driver.
    DEFLATE keeps the files readable by every GDAL build and by DuckDB's spatial
    reader, and AUTO overviews let a reader open a world view in one range request.
    """
    out.parent.mkdir(parents=True, exist_ok=True)
    if out.exists() and not overwrite:
        return "skipped: output exists"
    extra = list(extra or [])
    env = None
    if have("rio"):
        cmd = [cli("rio"), "cogeo", "create", src, out, "--cog-profile", "deflate",
               "--overview-resampling", "average", *extra]
        env = rasterio_env()  # rio needs its own PROJ database; see _bundled_proj_data
    elif have("gdal_translate"):
        cmd = ["gdal_translate", "-of", "COG", "-co", "COMPRESS=DEFLATE",
               "-co", "OVERVIEWS=AUTO", *extra, src, out]
    else:
        raise SystemExit("no COG writer: install rio-cogeo (pip install rio-cogeo) or GDAL")
    run(cmd, env=env)
    shown = " ".join(str(c) for c in cmd)
    return shown.replace(str(src), src.name).replace(str(out), out.name).replace(str(BIN) + "/", "")


def gdal_info(path: Path | str, *, stats: bool = True) -> dict:
    """`gdalinfo -json` for one raster.

    `stats=False` skips the statistics pass, which reads every pixel: use it when
    only the grid, the transform or the data type is wanted. A statistics pass
    over a multi-gigabyte source also leaves a `.aux.xml` cache beside the file.
    """
    if not have("gdalinfo"):
        raise SystemExit("gdalinfo is not on PATH: install GDAL to describe a raster asset")
    cmd = ["gdalinfo", "-json", *(["-stats"] if stats else []), path]
    return json.loads(run(cmd).stdout)


def raster_fields(path: Path) -> dict:
    """`proj:` and `raster:bands` STAC fields for a COG, read from gdalinfo -json.

    GDAL 3.5 and later put the STAC spellings under a top-level `stac` key; older
    builds do not, so the shape, transform and CRS are rebuilt from the plain keys
    and each band is described from `bands[]`. Put the result on the asset, and add
    RASTER_EXT and PROJ_EXT to the collection's `stac_extensions`.
    """
    info = gdal_info(path)
    stac = info.get("stac") or {}
    out: dict[str, Any] = {}
    size = info.get("size") or []
    out["proj:shape"] = stac.get("proj:shape") or ([size[1], size[0]] if len(size) == 2 else None)
    gt = info.get("geoTransform")
    out["proj:transform"] = stac.get("proj:transform") or (
        [gt[1], gt[2], gt[0], gt[4], gt[5], gt[3], 0.0, 0.0, 1.0] if gt else None)
    cs = info.get("coordinateSystem") or {}
    code = cs.get("epsg") or (stac.get("proj:epsg") if "proj:epsg" in stac else None)
    if code:
        out["proj:code"] = f"EPSG:{code}" if not str(code).startswith("EPSG:") else str(code)
    elif stac.get("proj:wkt2") or cs.get("wkt"):
        out["proj:wkt2"] = stac.get("proj:wkt2") or cs.get("wkt")
    # GDAL's own `stac.raster:bands` is thin and one key behind the extension: it
    # spells the statistics object `stats`, which raster v1.1 calls `statistics`,
    # and it omits nodata, unit, scale and offset. Start from the plain `bands[]`,
    # which has all of them, and let GDAL's block fill any gap.
    stac_bands = stac.get("raster:bands") or []
    bands = []
    for i, b in enumerate(info.get("bands", [])):
        band: dict[str, Any] = {"data_type": (b.get("type") or "").lower()}
        for src_key, dst_key in (("noDataValue", "nodata"), ("scale", "scale"),
                                 ("offset", "offset"), ("unit", "unit")):
            if b.get(src_key) not in (None, ""):
                band[dst_key] = b[src_key]
        md = b.get("metadata", {}).get("", {})
        stats = {k: float(md[v]) for k, v in
                 (("minimum", "STATISTICS_MINIMUM"), ("maximum", "STATISTICS_MAXIMUM"),
                  ("mean", "STATISTICS_MEAN"), ("stddev", "STATISTICS_STDDEV"))
                 if v in md}
        extra = dict(stac_bands[i]) if i < len(stac_bands) else {}
        stats = stats or extra.pop("stats", None) or extra.pop("statistics", None)
        extra.pop("stats", None)
        extra.pop("statistics", None)
        if stats:
            band["statistics"] = stats
        for key, value in extra.items():
            band.setdefault(key, value)
        bands.append(band)
    out["raster:bands"] = bands or stac_bands
    return {k: v for k, v in out.items() if v is not None}


def overview_widths(band: dict) -> list[int]:
    """Pixel widths of a band's overview levels, largest first.

    `gdalinfo -json` reports each level as `{"size": [width, height]}`, not as a
    number, so a builder quoting overview sizes in its documentation needs this
    rather than `band["overviews"]` itself.
    """
    out = []
    for level in band.get("overviews", []):
        out.append(level["size"][0] if isinstance(level, dict) else int(level))
    return out


def cog_asset(path: Path, title: str, *, description: str | None = None,
              key: str = "data") -> tuple[str, dict]:
    """A `data`-role COG asset, with its `proj:` and `raster:bands` fields."""
    a: dict[str, Any] = {
        "href": f"./{path.name}",
        "type": COG_TYPE,
        "title": title,
        "roles": ["data"],
        "file:size": path.stat().st_size,
        "file:checksum": checksum(path),
        **raster_fields(path),
    }
    if description:
        a["description"] = description
    return key, a


# --- Raster styles -----------------------------------------------------------
# A COG is not a MapLibre source. MapLibre reads raster tiles, so a style for a
# raster collection points a `raster` source at a dynamic tiler that serves
# {z}/{x}/{y} PNGs from the published COG over HTTP range requests. TITILER is
# the public TiTiler demo (https://developmentseed.org/titiler/), which every
# reader can use without deploying anything; swap the host for your own TiTiler,
# rio-tiler service or GDAL-backed tiler and the rest of the URL is unchanged.
#
# No legend ever renders for a raster collection. portolan-browser derives a
# legend only from `fill-color` or `circle-color` with a `match` or `step`
# expression (see docs/research/styles-plan.md "Legend mechanics"); a `raster`
# layer carries neither, so every raster style description must say in words
# what its colours mean.
TITILER = "https://titiler.xyz"


def titiler_tiles(cog_url: str, params: dict[str, Any]) -> str:
    """A {z}/{x}/{y} PNG tile template for one COG, rendered by TiTiler.

    A `colormap` parameter is a JSON document (TiTiler reads intervals as
    `[[[min, max], [r, g, b, a]], ...]`), so lists and dicts are serialised as
    JSON rather than as Python repr.
    """
    from urllib.parse import urlencode

    flat = {"url": cog_url}
    for key, value in params.items():
        flat[key] = json.dumps(value, separators=(",", ":")) if isinstance(
            value, (list, dict)) else value
    return f"{TITILER}/cog/tiles/WebMercatorQuad/{{z}}/{{x}}/{{y}}.png?{urlencode(flat)}"


def cog_url(collection_id: str, cog_name: str) -> str:
    """The public URL of a COG asset in this catalog."""
    return f"{PUBLIC_BASE}/{coll_path(collection_id)}/{cog_name}"


def raster_style_doc(collection_id: str, cog_name: str, name: str, *,
                     params: dict[str, Any], attribution: str,
                     opacity: float = 1.0, resampling: str = "nearest",
                     bounds: list[float] | None = None, maxzoom: int = 12,
                     source_id: str | None = None) -> dict:
    """A MapLibre style for one COG, served as raster tiles by TiTiler.

    `params` are TiTiler query parameters (`rescale`, `colormap_name`,
    `colormap`, `expression`, `algorithm`, `nodata`), so one COG yields as many
    readings as the data supports. Never produces a legend: see TITILER above.
    """
    sid = source_id or coll_path(collection_id).replace("/", "-")
    src: dict[str, Any] = {
        "type": "raster",
        "tiles": [titiler_tiles(cog_url(collection_id, cog_name), params)],
        "tileSize": 256,
        "minzoom": 0,
        "maxzoom": maxzoom,
        "attribution": attribution,
    }
    if bounds:
        src["bounds"] = [round(v, 6) for v in bounds]
    return {
        "version": 8,
        "name": name,
        "metadata": {"portolan:collection": coll_path(collection_id),
                     "portolan:legend": "none (raster layer)"},
        "sources": {sid: src},
        "layers": [{
            "id": f"{sid}-raster",
            "type": "raster",
            "source": sid,
            "paint": {"raster-opacity": opacity, "raster-resampling": resampling},
        }],
    }


def xyz_link(collection_id: str, cog_name: str, params: dict[str, Any],
             title: str) -> dict:
    """A web-map-links `xyz` link for a COG, for a client that wants tiles only."""
    return {"rel": "xyz", "href": titiler_tiles(cog_url(collection_id, cog_name), params),
            "type": "image/png", "title": title}


# --- Styles ------------------------------------------------------------------
def _luminance(hex_colour: str) -> float | None:
    if not (isinstance(hex_colour, str) and re.fullmatch(r"#[0-9a-fA-F]{6}", hex_colour)):
        return None
    r, g, b = (int(hex_colour[i:i + 2], 16) / 255 for i in (1, 3, 5))
    lin = [c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in (r, g, b)]
    return 0.2126 * lin[0] + 0.7152 * lin[1] + 0.0722 * lin[2]


def _contrast(colour):
    lum = _luminance(colour)
    if lum is None:
        return "rgba(20,20,20,0.55)"
    return "rgba(20,20,20,0.6)" if lum > 0.18 else "rgba(255,255,255,0.85)"


def _mirror(expr):
    if isinstance(expr, str):
        return _contrast(expr)
    if not isinstance(expr, list) or not expr:
        return "rgba(20,20,20,0.55)"
    if expr[0] == "match":
        out = ["match", expr[1]]
        pairs = expr[2:-1]
        for i in range(0, len(pairs), 2):
            out += [pairs[i], _mirror(pairs[i + 1])]
        return out + [_mirror(expr[-1])]
    if expr[0] == "step":
        out = ["step", expr[1], _mirror(expr[2])]
        for i in range(3, len(expr) - 1, 2):
            out += [expr[i], _mirror(expr[i + 1])]
        return out
    return "rgba(20,20,20,0.55)"


def polish_styles(coll_dir: Path) -> None:
    """Give every match/step-coloured circle layer a per-class contrast stroke.

    Keeps pale and dark palette ends visible on light and dark basemaps.
    Idempotent; runs inside write_collection before style checksums.
    """
    for path in sorted((coll_dir / "styles").glob("*.json")):
        style = json.loads(path.read_text())
        changed = False
        for layer in style.get("layers", []):
            if layer.get("type") != "circle":
                continue
            paint = layer.setdefault("paint", {})
            colour = paint.get("circle-color")
            if not (isinstance(colour, list) and colour and colour[0] in ("match", "step")):
                continue
            if layer.get("metadata", {}).get("keep-stroke"):
                continue
            stroke = _mirror(colour)
            if paint.get("circle-stroke-color") != stroke:
                paint["circle-stroke-color"] = stroke
                changed = True
            width = ["interpolate", ["linear"], ["zoom"], 0, 0.3, 6, 0.5, 10, 0.9, 14, 1.2]
            if paint.get("circle-stroke-width") != width:
                paint["circle-stroke-width"] = width
                changed = True
            paint.pop("circle-stroke-opacity", None)
        if changed:
            path.write_text(json.dumps(style, indent=2, ensure_ascii=False) + "\n")


def match(field, pairs, fallback="#d9d9d9"):
    expr = ["match", ["get", field]]
    for k, v in pairs:
        expr += [k, v]
    return expr + [fallback]


def step(field, base, edges):
    expr = ["step", ["get", field], base]
    for edge, col in edges:
        expr += [edge, col]
    return expr


def style_doc(collection_id: str, pmtiles_name: str, name: str, layers: list[dict],
              attribution: str, labels: bool = False, source_id: str | None = None) -> dict:
    sid = source_id or collection_id
    s = {
        "version": 8,
        "name": name,
        "metadata": {"portolan:collection": coll_path(collection_id)},
        "sources": {sid: {"type": "vector", "url": f"pmtiles://../{pmtiles_name}",
                          "attribution": attribution}},
        "layers": layers,
    }
    if labels:
        s["glyphs"] = GLYPHS
    return s


def write_style_files(coll_dir: Path, styles: dict[str, dict]) -> None:
    sd = coll_dir / "styles"
    sd.mkdir(parents=True, exist_ok=True)
    for old in sd.glob("*.json"):
        if old.name not in styles:
            old.unlink()
    for fn, doc in styles.items():
        (sd / fn).write_text(json.dumps(doc, indent=2, ensure_ascii=False) + "\n")


def style_asset(coll_dir: Path, filename: str, title: str, default: bool, description: str) -> dict:
    path = coll_dir / "styles" / filename
    return {
        "href": f"./styles/{filename}",
        "type": STYLE_TYPE,
        "title": title,
        "description": description,
        "roles": ["style", "default"] if default else ["style"],
        "file:size": path.stat().st_size,
        "file:checksum": checksum(path),
    }


# --- Providers and licensing from the registry -----------------------------------
def providers(collection_id: str) -> list[dict]:
    t = entry(collection_id)
    return [*t["providers"], HOST_PROVIDER]


def license_link(collection_id: str) -> dict:
    """The `rel: license` link. The Portolan spec requires one on every collection.

    A `rights-reserved` collection has no license document to point at. GUR
    and the OSINT exporters publish data and state no terms at all. The link
    then points at the producer's own page, which is where a reader would look
    for terms, and the title says plainly that the producer states none. The
    link is never invented and never points at a license the producer did not
    grant.
    """
    t = entry(collection_id)
    if t.get("license_url"):
        return {"rel": "license", "href": t["license_url"], "type": "text/html",
                "title": t.get("license_title") or t.get("license") or "License"}
    return {"rel": "license", "href": t["source_page"], "type": "text/html",
            "title": (f"{t['source_name']}: the producer states no license and no "
                      "terms of use")}


def license_line(collection_id: str) -> str:
    """The `License: ...` sentence, or a plain statement that there is none."""
    t = entry(collection_id)
    if t.get("license_url"):
        title = t.get("license_title") or t.get("license") or "License"
        return f"License: [{title}]({t['license_url']})."
    return ("The producer publishes no license and no terms of use for this "
            f"data. See the producer's own page: {t['source_page']}.")


# The license classes, in the order the catalog documents them. The meanings are the
# ones AGENTS.md "Licenses: prominent, not structural" fixes; make_catalog.py writes them
# into the root and group READMEs, and every collection carries `license:<class>` as a STAC
# keyword so a browser or an agent can filter on it.
LICENSE_CLASSES = {
    "open": "Public domain, CC0, CC BY or OGL. GDELT's own terms count as open too. Use "
            "it for anything, with attribution where the producer asks for it.",
    "share-alike": "ODbL or CC BY-SA. Attribution, and a derived database must be released "
                   "under the same terms.",
    "noncommercial": "Any non-commercial term. Not usable in a commercial product.",
    "rights-reserved": "The producer has granted no license. This catalog hosts the data "
                       "anyway, for research, journalism and sanctions-compliance use, "
                       "with the producer's attribution and a takedown contact. All "
                       "rights remain with the producer.",
    "link-only": "The producer's terms forbid redistribution, so no data is mirrored here. "
                 "The collection holds the metadata and links to the producer's own download.",
}


def license_class(collection_id: str) -> str:
    cls = entry(collection_id).get("license_class")
    if cls not in LICENSE_CLASSES:
        raise ValueError(f"{collection_id}: license_class is {cls!r}, "
                         f"not one of {', '.join(LICENSE_CLASSES)}")
    return cls


def license_keyword(collection_id: str) -> str:
    return f"license:{license_class(collection_id)}"


def is_link_only(collection_id: str) -> bool:
    """True when the producer's terms forbid mirroring: metadata and links only."""
    return entry(collection_id).get("license_class") == "link-only"


# The four collection modes (AGENTS.md "Three collection modes", which despite its
# heading lists four), in the order the catalog documents them. `mode()` mirrors
# `license_class()`: it reads the registry entry and raises when the value is not
# one of these. `has_data()` is what builders and make_catalog.py call to decide
# whether a collection is expected to carry data assets at all.
MODES = {
    "mirror": "This catalog downloads the producer's data, converts it and hosts it.",
    "slice": "The upstream data already exists as a Portolan catalog. This catalog hosts "
             "a filtered subset, with OSINT-specific columns, styles and docs, and links "
             "back to the upstream collection.",
    "reference": "No data here. The collection points at the upstream Portolan "
                 "collection and gives a tested DuckDB recipe that joins it to this "
                 "catalog's collections.",
    "link-only": "No data here, because the producer's terms forbid mirroring. The "
                 "collection holds metadata and a link to the producer's own download.",
}


def mode(collection_id: str) -> str:
    m = entry(collection_id).get("mode")
    if m not in MODES:
        raise ValueError(f"{collection_id}: mode is {m!r}, "
                         f"not one of {', '.join(MODES)}")
    return m


def has_data(collection_id: str) -> bool:
    """True for `mirror` and `slice`, which carry data assets; False for `reference`
    and `link-only`, which carry metadata only. `is_link_only()` stays the narrower
    check a `link-only`-specific caller already relies on.
    """
    return mode(collection_id) in ("mirror", "slice")


# --- Collection writer -------------------------------------------------------------
def data_asset(path: Path, title: str, *, row_count: int | None, description: str | None = None,
               primary_geometry: str | None = "geometry", key: str = "data") -> tuple[str, dict]:
    a = {
        "href": f"./{path.name}",
        "type": "application/vnd.apache.parquet",
        "title": title,
        "roles": ["data"],
        "file:size": path.stat().st_size,
        "file:checksum": checksum(path),
    }
    if not description:
        # rashid PTL-AST-010 wants a description on every asset. Derive one
        # from what the file is, so a builder that passes none still gets a
        # true sentence rather than a warning. Every data file in this
        # catalog is written the same way, by gpio_sort.
        shape = "GeoParquet 2.0, CRS84 longitude and latitude" if primary_geometry \
            else "Parquet with no geometry column"
        count = f"{row_count:,} rows. " if row_count is not None else ""
        description = (f"{shape}. {count}Hilbert-sorted, with a bbox covering "
                       "column for a reader that does not know GeoParquet 2.0, "
                       "and zstd compression. Query it in place with DuckDB "
                       "over HTTP range requests.")
    a["description"] = description
    if primary_geometry:
        a["table:primary_geometry"] = primary_geometry
    if row_count is not None:
        a["table:row_count"] = row_count
    return key, a


def upstream_data_asset(collection_id: str) -> tuple[str, dict] | None:
    """A `data`-role asset pointing at the upstream's own data, or None.

    A `reference` collection holds no data of its own. The data it points at
    is real, open and addressable: it sits in another Portolan catalog at a
    stable URL. rashid PTL-AST-007 wants every collection to refer to its
    primary data with a data-role asset, an item that has one, or a
    `partition:glob`. A reference collection satisfies that honestly, by
    naming the upstream file, with an absolute href so no reader mistakes it
    for a copy that this catalog hosts. The asset carries both the `source`
    and the `data` role, because both are true of it.

    A `link-only` collection gets nothing here, and keeps failing
    PTL-AST-007. That failure is accurate. The producer's terms forbid
    redistribution, so this catalog cannot supply the data and must not
    claim to. DeepStateMap's terms name proxying the API as prohibited.

    Reads `upstream_data` from the registry entry:
        {"href": "<absolute url>", "type": "<media type>",
         "title": "...", "description": "...",
         "partition_glob": "<optional>"}
    """
    t = entry(collection_id)
    if mode(collection_id) != "reference":
        return None
    up = t.get("upstream_data")
    if not up:
        return None
    href = up["href"]
    if not href.startswith("http"):
        raise SystemExit(
            f"{collection_id}: upstream_data href must be absolute, so a "
            f"reader cannot mistake it for a local copy: {href!r}")
    asset = {
        "href": href,
        "type": up.get("type", "application/vnd.apache.parquet"),
        "title": up["title"],
        # All three roles are true, and rashid counts the asset.
        #   data     this is the collection's primary data, which is what
        #            PTL-AST-007 asks for. A probe against rashid 0.4.0
        #            confirms that "source" alone does not satisfy it.
        #   source   the file is the producer's own.
        #   external another host serves it, not this catalog.
        # The `external` role is the convention a published Portolan
        # catalog already uses for data it points at but does not hold.
        # See nlebovits/pergamino-ide, whose catastro/edificios_overture
        # items carry roles ["data", "external"] with an absolute href
        # into Overture's own bucket.
        "roles": ["source", "data", "external"],
        "description": up.get("description") or (
            f"{up['title']}. Hosted by the upstream Portolan catalog, not by "
            "this catalog. This collection holds no data of its own: it "
            "points at the upstream and gives a tested query that joins it "
            "to this catalog's collections."),
    }
    return up.get("key", "upstream-data"), asset


def write_collection(
    *,
    collection_id: str,
    title: str,
    description: str,
    keywords: list[str],
    bbox: list[float],
    temporal: tuple[str, str | None],
    row_count: int | None,
    columns: list[dict],
    data_path: Path | None,
    data_title: str | None,
    pmtiles_path: Path | None,
    pmtiles_title: str | None,
    styles: list[dict],
    extra_assets: dict | None = None,
    extra_links: list[dict] | None = None,
    primary_geometry: str | None = "geometry",
    extra_fields: dict | None = None,
) -> dict:
    """Write catalog/<group>/<id>/collection.json and return it.

    `styles`: list of {"file", "title", "description", "default"}; the style
    JSON files must already exist under the collection's styles/ directory.
    `temporal`: (start, end) ISO datetimes; end None = open.
    The source page (`via`), license, providers and attribution come from
    tools/sources.json.

    A `link-only` collection (the producer's terms forbid mirroring) passes
    `data_path=None`, `pmtiles_path=None`, `styles=[]` and `row_count=None`: it
    gets no data asset and no table fields, only its metadata and its links.
    """
    t = entry(collection_id)
    if is_link_only(collection_id) and data_path is not None:
        raise ValueError(f"{collection_id} is link-only: it must carry no data asset")
    cpath = coll_path(collection_id)
    # A registry entry with no `group` (the featured `all-conflict-events`
    # root entry point; AGENTS.md "Catalog shape") has no group to look up:
    # group() raises on it (make_catalog.py documents the same gap for its
    # own call sites). Its parent IS the root catalog, so the parent link's
    # title falls back to ROOT_TITLE instead of a group's title.
    g = group(collection_id) if t.get("group") else None
    coll_dir = CATALOG / cpath
    coll_dir.mkdir(parents=True, exist_ok=True)
    rel = f"{cpath}/collection.json"
    up = "../" * (cpath.count("/") + 1)

    assets: dict[str, Any] = {}
    if data_path is not None:
        k, a = data_asset(data_path, data_title, row_count=row_count,
                          primary_geometry=primary_geometry)
        assets[k] = a
    layers: dict[str, list[str]] = {}
    if pmtiles_path is not None:
        layers = pmtiles_layers(pmtiles_path)
        assets["pmtiles"] = {
            "href": f"./{pmtiles_path.name}",
            "type": "application/vnd.pmtiles",
            "title": pmtiles_title,
            "roles": ["visual"],
            "file:size": pmtiles_path.stat().st_size,
            "file:checksum": checksum(pmtiles_path),
            "pmtiles:layers": list(layers),
        }
    if styles:
        if sum(bool(s["default"]) for s in styles) != 1:
            raise ValueError("exactly one style must be the default")
        polish_styles(coll_dir)
        for s in styles:
            assets["style-" + Path(s["file"]).stem] = style_asset(
                coll_dir, s["file"], s["title"], s["default"], s["description"])
    thumb = coll_dir / "thumbnail.png"
    if thumb.exists():
        assets["thumbnail"] = {
            "href": "./thumbnail.png", "type": "image/png",
            "title": "Thumbnail rendered from the default style",
            "roles": ["thumbnail"],
            "file:size": thumb.stat().st_size, "file:checksum": checksum(thumb),
        }
    for src in t.get("source_assets", []):
        if src["key"] in assets:
            raise SystemExit(
                f"{t['id']}: registry source_assets key {src['key']!r} collides "
                f"with a built asset; rename it (e.g. source-<name>)")
        roles = list(src.get("roles", ["source"]))
        # Another host serves this file, so it is external. A published
        # Portolan catalog already uses this role for data it points at but
        # does not hold: see nlebovits/pergamino-ide, whose Overture and
        # Sentinel-2 assets carry ["data", "external"] and
        # ["data", "visual", "external"] with absolute hrefs into other
        # people's buckets. Only an absolute href earns the role. A file
        # this catalog hosts has a relative href and is not external.
        if src["href"].startswith("http") and "external" not in roles:
            roles.append("external")
        src_desc = src.get("description")
        if not src_desc:
            # rashid PTL-AST-010 again. A source asset is the producer's own
            # file, which this catalog converted but does not host. Say that.
            src_desc = (f"{src['title']}. The producer's own file, at the "
                        "producer's own URL. This catalog converted it and "
                        "does not host a copy of it at this path.")
        assets[src["key"]] = {
            "href": src["href"], "type": src["type"], "title": src["title"],
            "roles": roles, "description": src_desc,
        }
    up_asset = upstream_data_asset(collection_id)
    if up_asset is not None:
        assets[up_asset[0]] = up_asset[1]
    if extra_assets:
        assets.update(extra_assets)

    links = [
        {"rel": "root", "href": f"{up}catalog.json", "type": "application/json", "title": ROOT_TITLE},
        {"rel": "parent", "href": "../catalog.json", "type": "application/json",
         "title": g["title"] if g else ROOT_TITLE},
        {"rel": "self", "href": json_url(rel), "type": "application/json", "title": title},
        icon_link(up, collection_id, f"{title} icon"),
        {"rel": "describedby", "href": "./README.md", "type": "text/markdown", "title": "Collection README"},
        {"rel": "agents", "href": "./AGENTS.md", "type": "text/markdown", "title": "Collection agent guide"},
        {"rel": "via", "href": t["source_page"], "type": "text/html",
         "title": f"{t['source_name']} (original source)"},
        license_link(collection_id),
    ]
    for extra in t.get("links", []):
        links.append(extra)
    if pmtiles_path is not None:
        links.append({"rel": "pmtiles", "href": f"./{pmtiles_path.name}",
                      "type": "application/vnd.pmtiles", "title": pmtiles_title,
                      "pmtiles:layers": list(layers)})
    links += navigation_links(rel, title)
    if extra_links:
        links.extend(extra_links)

    # The web-map-links extension's schema requires at least one link whose
    # `rel` is xyz/wms/wmts/tilejson/pmtiles/3d-tiles whenever it is declared
    # (https://stac-extensions.github.io/web-map-links/v1.3.0/schema.json); only
    # a `pmtiles_path` collection ever adds such a link (the "pmtiles" rel
    # above), so declaring the extension on a link-only or otherwise mapless
    # collection fails validation. Likewise table:columns/table:row_count only
    # ever apply when there is a data asset to describe.
    extensions = [PORTOLAN_SCHEMA, FILE_EXT]
    if data_path is not None or columns:
        extensions.append(TABLE_EXT)
    if pmtiles_path is not None:
        extensions.append(WEB_MAP_LINKS_EXT)
    coll: dict[str, Any] = {
        "type": "Collection",
        "stac_version": "1.1.0",
        "stac_extensions": extensions,
        "id": cpath,
        "title": title,
        "description": description,
        # The registry holds the spec-valid value. rashid PTL-LIC-003 rejects
        # "proprietary", so a rights-reserved entry carries "other" instead.
        "license": t["license"] or "other",
        "keywords": [*keywords, license_keyword(collection_id)]
        if license_keyword(collection_id) not in keywords else keywords,
        "providers": providers(collection_id),
        "attribution": t["attribution"],
        "extent": {
            "spatial": {"bbox": [[round(v, 6) for v in bbox]]},
            "temporal": {"interval": [[temporal[0], temporal[1]]]},
        },
        "updated": now_iso(),
        "assets": assets,
        "links": links,
    }
    if row_count is not None:
        coll["table:row_count"] = row_count
    if columns:
        coll["table:columns"] = columns
    if primary_geometry and data_path is not None:
        coll["table:primary_geometry"] = primary_geometry
    if t.get("release"):
        coll["osint:source_release"] = t["release"]
    if extra_fields:
        coll.update(extra_fields)
    (coll_dir / "collection.json").write_text(json.dumps(coll, indent=2, ensure_ascii=False) + "\n")
    return coll


def citation(collection_id: str) -> str:
    t = entry(collection_id)
    return t.get("citation") or f"{t['source_name']}."


def license_notice(collection_id: str) -> str:
    """The license line a collection README and description open with.

    AGENTS.md "Licenses: prominent, not structural": the producer's own words with
    the URL, a bold notice first for `noncommercial`, `rights-reserved` and
    `link-only`, and the share-alike obligation stated for `share-alike`.
    """
    t = entry(collection_id)
    cls = license_class(collection_id)
    line = license_line(collection_id)
    if cls == "link-only":
        return ("**No data is mirrored here.** The producer's terms forbid redistribution, so "
                "this collection holds the metadata and links to the producer's own download "
                f"page. {line}")
    if cls == "rights-reserved":
        producer = ", ".join(p["name"] for p in t["providers"] if "producer" in p["roles"])
        producer = producer or "the producer"
        return (f"**No license is granted.** All rights remain with {producer}. This "
                "catalog publishes the data for research, journalism and "
                f"sanctions-compliance use, with the producer's attribution. {line} "
                f"Takedown on request: [open an issue]({REPO}/issues).")
    if cls == "noncommercial":
        return ("**Non-commercial use only.** The producer's terms bar commercial use of this "
                f"data, and of anything derived from it. {line}")
    if cls == "share-alike":
        return (f"{line} Share-alike: attribution is required, and a database derived from this "
                "one must be released under the same terms.")
    return line


def write_readme(collection_id: str, body_markdown: str) -> None:
    """README.md = generated header + license notice + builder-supplied body + footer.

    The builder owns the body. Never edit README.md by hand; edit the builder.
    """
    t = entry(collection_id)
    cpath = coll_path(collection_id)
    coll = json.loads((CATALOG / cpath / "collection.json").read_text())
    rel = f"{cpath}/collection.json"
    a = coll["assets"]

    def size(b):
        return f"{b / 1e9:.2f} GB" if b >= 1e9 else f"{b / 1e6:.1f} MB"

    files = []
    for key, v in a.items():
        if "data" in v.get("roles", []) or key == "pmtiles":
            kind = ("GeoParquet" if v["type"].endswith("parquet")
                    else "COG" if "geotiff" in v["type"] else "PMTiles")
            name = Path(v["href"]).name
            # An external asset names a file another host serves, so its href
            # is already absolute and this catalog has no size for it. Linking
            # it under PUBLIC_BASE would point at a file that does not exist
            # there. A `reference` collection carries exactly such an asset.
            if "external" in v.get("roles", []) or v["href"].startswith("http"):
                files.append(
                    f"| {kind} | [`{name}`]({v['href']}) | upstream |")
            else:
                files.append(
                    f"| {kind} | [`{name}`]({PUBLIC_BASE}/{cpath}/{name}) "
                    f"| {size(v['file:size'])} |")
    styles = [v for k, v in a.items() if k.startswith("style-")]
    style_rows = "\n".join(
        f"| {s['title']}{' (default)' if 'default' in s['roles'] else ''} | {s['description']} |"
        for s in styles)
    style_block = f"""## Map styles

| Style | What it shows |
|---|---|
{style_rows}
""" if styles else ""
    sources_rows = "\n".join(
        f"- [{s['title']}]({s['href']})" for s in t.get("source_assets", []))
    rows = coll.get("table:row_count")
    # A raster collection has files but no rows: it is described by `raster:bands`
    # and `proj:` on the COG asset, not by `table:row_count` and `table:columns`.
    detail = (f"""Row count: {rows:,} (`table:row_count` in [collection.json](collection.json)).
Column meanings: `table:columns` in the same file, and the
[agent guide](AGENTS.md) for join keys, quirks and tested queries."""
              if rows is not None else
              """Pixel grid, CRS and per-band data type, nodata and statistics: `proj:` and
`raster:bands` on the data asset in [collection.json](collection.json). The
[agent guide](AGENTS.md) has the sampling recipes and the quirks.""")
    files_block = f"""## Files

| Asset | File | Size |
|---|---|---|
{chr(10).join(files)}

{detail}
""" if files else """## Files

None. This collection carries no data assets; see the license notice above and the
`source`-role link in [collection.json](collection.json) for the producer's own download.
"""
    text = f"""# {coll['title']}

{nav_markdown(rel)}

{license_notice(collection_id)}

{body_markdown.strip()}

{files_block}
{style_block}
## Source and license

Producer: {', '.join(f"[{p['name']}]({p['url']})" for p in t['providers'] if 'producer' in p['roles'])}.
Original source: [{t['source_name']}]({t['source_page']}).
{('Original files:' + chr(10) + chr(10) + sources_rows + chr(10)) if sources_rows else ''}
Mirrored release: **{t.get('release', 'see collection.json `updated`')}**.

{license_line(collection_id)} {t.get('license_note', '')}

Attribution: *{t.get('attribution') or t['source_name']}*

Cite as: *{citation(collection_id)}*

{t.get('changes_note', 'Changes from the source: format conversion to GeoParquet 2.0 and PMTiles, snake_case column names and geometry built from the source coordinates. Columns marked *Derived.* are computed by this catalog; every other value is as published.')}
The producer does not endorse this mirror.
"""
    (CATALOG / cpath / "README.md").write_text(re.sub(r"\n{3,}", "\n\n", text))
