#!/usr/bin/env python3
"""Refresh each thumbnail asset's file:size and file:checksum.

    python3 tools/refresh_thumbnails.py

A builder writes collection.json, and it records the thumbnail's size and
checksum at that moment. tools/thumbnail_render.py draws the thumbnail
after the builder runs, because the renderer needs the PMTiles that the
builder produces. The new image has different bytes, so the recorded size
and checksum go stale, and rashid reports PTL-DAT-001 and PTL-DAT-002.

This tool rewrites those 2 fields from the bytes on disk. It changes
nothing else. Run it after a thumbnail render and before a publish. The
alternative is to run every builder again, which re-downloads GDELT and
scrapes the GUR site for no gain.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import osintcommon as mc  # noqa: E402


def main() -> int:
    changed = 0
    # Most collections live 2 levels down (catalog/<group>/<id>/). The
    # featured entry point, all-conflict-events, has no group (AGENTS.md
    # "Catalog shape") and lives 1 level down (catalog/<id>/), which
    # "*/*/collection.json" alone never matches, so its thumbnail silently
    # never got refreshed. Union both depths; no group dir holds a
    # collection.json of its own (only catalog.json), so the 1-level glob
    # adds no false positive.
    paths = sorted(set(mc.CATALOG.glob("*/collection.json"))
                   | set(mc.CATALOG.glob("*/*/collection.json")))
    for cj in paths:
        doc = json.loads(cj.read_text())
        assets = doc.get("assets", {})
        hit = False
        for name, a in assets.items():
            if "thumbnail" not in a.get("roles", []):
                continue
            img = cj.parent / Path(a["href"]).name
            if not img.exists():
                print(f"  missing image for {doc['id']}: {img.name}")
                continue
            size, csum = img.stat().st_size, mc.checksum(img)
            if a.get("file:size") != size or a.get("file:checksum") != csum:
                a["file:size"], a["file:checksum"] = size, csum
                hit = True
        if hit:
            cj.write_text(json.dumps(doc, indent=2) + "\n")
            changed += 1
            print(f"  refreshed {doc['id']}")
    print(f"{changed} collection(s) updated")
    return 0


if __name__ == "__main__":
    sys.exit(main())
