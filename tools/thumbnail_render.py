#!/usr/bin/env python3
"""Render a collection thumbnail with chiitiler over the Portolan basemap.

    python3 tools/thumbnail_render.py <collection-id> [--bbox ...] [--flavor light]

This replaces the buildstyle.py step of the portolan-thumbnails skill. The
skill puts a raster basemap under the data, and it reads the PMTiles from
beside collection.json. This catalog needs 2 changes.

- The basemap is the Protomaps basemap that tiles.portolan-sdi.org serves,
  at /basemaps/styles/protomaps-<flavor>.json. That basemap is vector, so
  it cannot go in a raster source. Its layers go under the collection's
  layers instead. The server rasterizes other tilesets at
  /rendered/<catalog>/<collection>/<style>/{z}/{x}/{y}.png, but it
  publishes no raster form of a basemap.
  The Overture basemap on the same server fails over Ukraine. Its vector
  tiles answer 502 "tile exceeds the size limit" at z4, z5 and z6, and the
  rasterizer answers 502 "render failed" at z0, z5, z6 and z7. Ukraine is
  most of this catalog. The Protomaps basemap answers 200 at every zoom
  from 0 to 15, and its tiles are 60 KB to 160 KB.
- The PMTiles archive lives in staging/publish, because catalog/ holds
  metadata only and the boundary gate fails on a data file inside it.

Label layers are dropped from the basemap and from the collection style.
A thumbnail is about 350x230 in the browser card, and a label is noise at
that size. Dropping them also removes the glyphs dependency, which kills
the renderer when a font fetch fails.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import subprocess
import sys
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import osintcommon as mc  # noqa: E402

PORT = 13579
BASEMAP_STYLE = "https://tiles.portolan-sdi.org/basemaps/styles/protomaps-%s.json"
UA = {"User-Agent": "portolan-mirrors-osint-catalog "
                    "(+https://github.com/portolan-mirrors/osint-catalog)"}
WORK = Path("/private/tmp/claude-501/s/374750021131/scratchpad/portolan-thumbs")


def basemap(flavor: str) -> dict:
    cache = WORK / f"basemap-{flavor}.json"
    if not cache.exists():
        cache.parent.mkdir(parents=True, exist_ok=True)
        req = urllib.request.Request(BASEMAP_STYLE % flavor, headers=UA)
        cache.write_bytes(urllib.request.urlopen(req, timeout=40).read())
    return json.loads(cache.read_text())


def zoom_range(pmtiles: Path) -> tuple[int, int]:
    h = pmtiles.open("rb").read(127)
    return h[100], h[101]


def build(cid: str, flavor: str) -> tuple[dict, dict, dict, Path]:
    cpath = mc.coll_path(cid)
    cdir = mc.CATALOG / cpath
    coll = json.loads((cdir / "collection.json").read_text())
    default = next(a for a in coll["assets"].values()
                   if "default" in a.get("roles", []))
    style = json.loads((cdir / default["href"]).read_text())
    arc = mc.PUBLISH / cpath / f"{cpath.split('/')[-1]}.pmtiles"
    if not arc.exists():
        raise SystemExit(f"{cid}: no archive at {arc}")
    minz, maxz = zoom_range(arc)
    # chiitiler caches an archive by its URL. A rebuild writes new bytes to
    # the same path, and the server then reads the old bytes and fails with
    # Z_DATA_ERROR. Point each render at a link whose name carries the
    # archive's size and modification time, so a rebuild gets a new cache
    # key. A link costs nothing, and firms-conflict-fires is 395 MB.
    stamp = f"{arc.stat().st_size}-{int(arc.stat().st_mtime)}"
    link = WORK / "arc" / f"{cpath.split('/')[-1]}-{stamp}.pmtiles"
    link.parent.mkdir(parents=True, exist_ok=True)
    if not link.exists():
        link.symlink_to(arc)
    arc = link

    def local(src: dict | None = None) -> dict:
        return {"type": (src or {}).get("type", "vector"),
                "tiles": [f"pmtiles://{arc}/{{z}}/{{x}}/{{y}}"],
                "minzoom": minz, "maxzoom": maxz}

    layers = [l for l in style.get("layers", []) if l.get("type") != "symbol"]
    sources = {k: local(v) for k, v in style.get("sources", {}).items()} \
        or {"data": local()}

    white = {"id": "background", "type": "background",
             "paint": {"background-color": "#ffffff"}}
    bm = basemap(flavor)
    bm_layers = []
    for l in bm.get("layers", []):
        if l.get("type") == "symbol":
            continue
        l = dict(l)
        # The basemap and the collection style can use the same layer id.
        l["id"] = f"bm-{l['id']}"
        bm_layers.append(l)

    render = dict(style)
    render["sources"] = {**bm.get("sources", {}), **sources}
    render["layers"] = [white] + bm_layers + layers
    render.pop("glyphs", None)
    render.pop("sprite", None)

    probe = dict(style)
    probe["sources"] = sources
    probe["layers"] = [white] + layers
    probe.pop("glyphs", None)
    probe.pop("sprite", None)

    blank = {"version": 8, "sources": {}, "layers": [white]}
    return render, probe, blank, cdir / "thumbnail.png"


def clip(style: dict, bbox: str, size: int, out: Path, fmt: str = "png",
         quality: int = 90) -> str:
    body = json.dumps({"style": style}).encode()
    url = f"http://localhost:{PORT}/clip.{fmt}?bbox={bbox}&size={size}&quality={quality}"
    p = subprocess.run(
        ["curl", "-s", "-X", "POST", url, "-H", "Content-Type: application/json",
         "--data-binary", "@-", "-o", str(out), "-w", "%{http_code}"],
        input=body, capture_output=True)
    return p.stdout.decode().strip()


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("collection")
    ap.add_argument("--bbox", required=True)
    # Grayscale, so the data carries the only colour in the frame. The
    # light flavor paints a saturated cyan ocean that competes with the
    # points.
    ap.add_argument("--flavor", default="grayscale")
    ap.add_argument("--size", type=int, default=1024)
    args = ap.parse_args()

    WORK.mkdir(parents=True, exist_ok=True)
    render, probe, blank, out = build(args.collection, args.flavor)
    code = clip(render, args.bbox, args.size, out)
    if code != "200":
        head = out.read_bytes()[:160].decode("utf8", "replace")
        out.unlink(missing_ok=True)
        print(f"FAIL http={code} {head}")
        return 1
    clip(probe, args.bbox, 256, WORK / "probe.png")
    clip(blank, args.bbox, 256, WORK / "blank.png")
    ph = hashlib.sha256((WORK / "probe.png").read_bytes()).hexdigest()
    bh = hashlib.sha256((WORK / "blank.png").read_bytes()).hexdigest()
    ps = (WORK / "probe.png").stat().st_size
    bs = (WORK / "blank.png").stat().st_size
    gate1 = ("FAIL-empty" if ph == bh
             else "WARN-sparse" if ps < bs * 1.15 else "PASS")
    print(f"gate1={gate1} probe={ps} blank={bs} "
          f"bytes={out.stat().st_size} out={out}")
    return 0 if gate1 != "FAIL-empty" else 1


if __name__ == "__main__":
    sys.exit(main())
