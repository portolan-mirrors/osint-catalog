#!/usr/bin/env python3
"""Draw the catalog, subcatalog and collection icons as PNG.

    python tools/icons.py [--sheet]

One hue per group, a white glyph per collection, drawn from plain geometry
with Pillow (no third-party logos). stac-js rejects SVG icons, hence PNG.
`--sheet` also writes staging/icon-sheet.png for review.

A new collection needs an entry in GLYPHS (collection id -> glyph name);
without one it gets the group's glyph. A collection with `"group": null` in
the registry (the root featured entry point, `all-conflict-events`, per the
airports `all-airports` pattern BUILDER_BRIEF describes) takes the catalog's
own hue, so it reads as the catalog's front door rather than any one group's
layer.
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parent))
from osintcommon import CATALOG, ROOT, registry  # noqa: E402

OUT = CATALOG / "_assets" / "icons"
S = 256  # drawn at 4x, saved at 64 px
W = "white"

# One hue per group slug in tools/sources.json, plus "catalog" for the root icon
# and for a collection whose registry entry has no group. A group with no entry
# here raises a KeyError in main(), which is the point: a new group picks its
# own hue. None of these is red: red is reserved, inside each collection's own
# map styles (see eunat.py), for fatalities and destroyed structures only.
HUES = {
    "catalog": "#15223b",
    "conflict-events": "#8c3a2b",
    "gdelt": "#1f7a72",
    "shadow-fleet-sanctions": "#3c4a7a",
    "damage-assessments": "#b5651d",
    "investigations": "#6a3e75",
    "frontlines": "#5c6b2f",
    "signals": "#caa618",
    "reference": "#55606b",
}


def globe(d):
    """The catalog itself, and any collection with no group of its own."""
    d.ellipse([40, 40, 216, 216], outline=W, width=12)
    d.ellipse([92, 40, 164, 216], outline=W, width=10)
    d.line([(40, 128), (216, 128)], fill=W, width=10)


def burst(d):
    """Conflict events: a radiating burst, read as an incident marker, not a
    wound or a weapon."""
    cx, cy, r_out, r_in = 128, 128, 110, 42
    pts = []
    for i in range(16):
        ang = math.pi * 2 * i / 16
        r = r_out if i % 2 == 0 else r_in
        pts.append((cx + r * math.cos(ang), cy + r * math.sin(ang)))
    d.polygon(pts, fill=W)


def signal(d):
    """GDELT: a broadcast radiating from a source, read as coverage, not a
    target."""
    d.ellipse([108, 182, 148, 222], fill=W)
    for r in (40, 76, 112):
        d.arc([128 - r, 202 - r, 128 + r, 202 + r], 195, 345, fill=W, width=14)


def vessel(d):
    """A vessel under sanction or suspected of evading it."""
    d.polygon([(40, 150), (216, 150), (184, 212), (72, 212)], fill=W)
    d.rectangle([120, 60, 134, 150], fill=W)
    d.polygon([(140, 66), (200, 118), (140, 118)], fill=W)


def anchor(d):
    """A port: where a vessel is recorded calling."""
    d.ellipse([110, 36, 146, 72], outline=W, width=12)
    d.rectangle([120, 72, 136, 196], fill=W)
    d.arc([54, 110, 202, 220], 20, 160, fill=W, width=14)
    d.polygon([(54, 150), (76, 174), (42, 182)], fill=W)
    d.polygon([(202, 150), (180, 174), (214, 182)], fill=W)


def building(d):
    """A company: the owner or operator of a sanctioned vessel."""
    d.rectangle([64, 48, 192, 220], outline=W, width=12)
    for y in (80, 116, 152, 184):
        for x in (84, 140):
            d.rectangle([x, y, x + 32, y + 20], fill=W)


def person(d):
    """A master of record, drawn as an abstract figure and never a likeness."""
    d.ellipse([98, 40, 158, 100], fill=W)
    d.rounded_rectangle([72, 112, 184, 220], radius=36, fill=W)


def aircraft(d):
    """An aircraft on a sanctions list."""
    d.polygon([(128, 32), (148, 120), (148, 170), (128, 224), (108, 170), (108, 120)], fill=W)
    d.polygon([(40, 150), (108, 130), (108, 162), (40, 180)], fill=W)
    d.polygon([(216, 150), (148, 130), (148, 162), (216, 180)], fill=W)


def gear(d):
    """A weapon component, drawn as a plain mechanical part, not a weapon."""
    d.ellipse([84, 84, 172, 172], outline=W, width=16)
    for i in range(8):
        ang = math.pi * 2 * i / 8
        cx, cy = 128 + 100 * math.cos(ang), 128 + 100 * math.sin(ang)
        d.rectangle([cx - 13, cy - 13, cx + 13, cy + 13], fill=W)


def roster(d):
    """A sanctions list: named entities under designation."""
    d.rectangle([56, 44, 200, 212], outline=W, width=12)
    for y in (76, 112, 148, 180):
        d.ellipse([72, y, 88, y + 16], fill=W)
        d.line([(100, y + 8), (184, y + 8)], fill=W, width=10)


def rubble(d):
    """A damage assessment: a structure with a corner broken away."""
    d.polygon([(56, 212), (56, 92), (160, 92), (160, 140), (120, 160), (168, 190), (168, 212)], fill=W)
    d.rectangle([168, 160, 200, 212], fill=W)


def lens(d):
    """An OSINT investigation: evidence examined closely."""
    d.ellipse([48, 48, 168, 168], outline=W, width=16)
    d.line([(152, 152), (216, 216)], fill=W, width=22)


def network(d):
    """A network of linked entities: an ownership trail or a knowledge-graph
    record."""
    pts = [(80, 72), (176, 72), (128, 150), (60, 196), (196, 196)]
    for a, b in ((0, 2), (1, 2), (2, 3), (2, 4), (3, 4)):
        d.line([pts[a], pts[b]], fill=W, width=10)
    for x, y in pts:
        d.ellipse([x - 16, y - 16, x + 16, y + 16], fill=W)


def pin(d):
    """A place named in text: a map pin, not an event of its own."""
    d.ellipse([72, 32, 184, 144], fill=W)
    d.polygon([(88, 120), (168, 120), (128, 224)], fill=W)
    d.ellipse([108, 68, 148, 108], fill=HUES["gdelt"])


def book(d):
    """Mentions: the articles that reported an event."""
    d.rectangle([56, 56, 124, 200], outline=W, width=12)
    d.rectangle([132, 56, 200, 200], outline=W, width=12)
    for y in (90, 120, 150):
        d.line([(72, y), (108, y)], fill=W, width=8)
        d.line([(148, y), (184, y)], fill=W, width=8)


def grid(d):
    """A regular grid: PRIO-GRID cells or the GDELT H3 aggregate."""
    for i in range(3):
        for j in range(3):
            x, y = 52 + i * 54, 52 + j * 54
            d.rectangle([x, y, x + 44, y + 44], fill=W if (i + j) % 2 == 0 else None, outline=W, width=8)


def chart(d):
    """A forecast or a count, shown as a bar chart."""
    for i, h in enumerate([60, 110, 160, 90]):
        d.rectangle([52 + i * 42, 210 - h, 82 + i * 42, 210], fill=W)


def flag(d):
    """A frontline: ground claimed as of a date, not a nation's own flag."""
    d.rectangle([60, 36, 72, 220], fill=W)
    d.polygon([(72, 40), (200, 64), (150, 100), (200, 136), (72, 136)], fill=W)


def flare(d):
    """A fire detection or an alert: a flame, read as a signal to check."""
    d.polygon([(128, 24), (176, 120), (160, 170), (128, 232), (96, 170), (80, 120)], fill=W)
    d.ellipse([104, 140, 152, 188], fill=HUES["signals"])


def shield(d):
    """An alert badge, used only for the air-raid alert collection, where it
    means a siren, not a weapon."""
    d.polygon([(128, 28), (212, 64), (196, 160), (128, 228), (60, 160), (44, 64)], fill=W)
    d.polygon([(128, 60), (180, 82), (170, 150), (128, 196), (86, 150), (76, 82)],
              fill=HUES["signals"])


def link(d):
    """A pointer to a collection in another Portolan catalog, not data of its
    own."""
    d.rounded_rectangle([36, 100, 140, 156], radius=28, outline=W, width=16)
    d.rounded_rectangle([116, 100, 220, 156], radius=28, outline=W, width=16)


def converge(d):
    """The featured merged table: several sources combined into one."""
    d.ellipse([48, 64, 160, 176], outline=W, width=14)
    d.ellipse([96, 64, 208, 176], outline=W, width=14)
    d.ellipse([72, 112, 184, 224], outline=W, width=14)


GLYPH_FUNCS = {"globe": globe, "burst": burst, "signal": signal, "vessel": vessel,
               "anchor": anchor, "building": building, "person": person, "aircraft": aircraft,
               "gear": gear, "roster": roster, "rubble": rubble, "lens": lens, "network": network,
               "pin": pin, "book": book, "grid": grid, "chart": chart, "flag": flag, "flare": flare,
               "shield": shield, "link": link, "converge": converge}

# One glyph per group slug. Every group needs an entry; a collection with no entry
# of its own in GLYPHS falls back to its group's glyph.
GROUP_GLYPH = {
    "catalog": "globe",
    "conflict-events": "burst",
    "gdelt": "signal",
    "shadow-fleet-sanctions": "vessel",
    "damage-assessments": "rubble",
    "investigations": "lens",
    "frontlines": "flag",
    "signals": "flare",
    "reference": "link",
}

# Per-collection glyphs: collection id -> a key of GLYPH_FUNCS. A builder adds its
# collection here when the group glyph does not say what the collection holds, and
# leaves it out when it does. Every `reference` collection is left out on purpose:
# each one really is the same thing, a pointer to another Portolan catalog, so the
# uniform "link" glyph is the honest reading, not a missing override. Keep this
# alphabetical within a group.
GLYPHS: dict[str, str] = {
    # conflict-events
    "priogrid-cells": "grid",
    "views-forecasts": "chart",
    # gdelt
    "gdelt-event-grid": "grid",
    "gdelt-gkg-conflict": "network",
    "gdelt-gkg-locations": "pin",
    "gdelt-mentions": "book",
    # shadow-fleet-sanctions
    "gur-aircraft": "aircraft",
    "gur-companies": "building",
    "gur-masters": "person",
    "gur-ports": "anchor",
    "gur-weapon-components": "gear",
    "ofac-sdn-vessels-aircraft": "roster",
    "sanctioned-vessels": "converge",
    "uk-sanctions-list": "roster",
    # investigations
    "icij-offshore-leaks": "network",
    # signals
    "ukraine-air-raid-alerts": "shield",
    # root (group: null)
    "all-conflict-events": "converge",
}


def draw(name: str, hue: str, glyph: str) -> Image.Image:
    im = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([4, 4, S - 4, S - 4], radius=48, fill=hue)
    GLYPH_FUNCS[glyph](d)
    out = im.resize((64, 64), Image.LANCZOS)
    out.save(OUT / f"{name}.png", optimize=True)
    return out


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    made = [draw("catalog", HUES["catalog"], "globe")]
    reg = registry()
    for g in reg["groups"]:
        made.append(draw(g["slug"], HUES[g["slug"]], GROUP_GLYPH[g["slug"]]))
    for t in reg["collections"]:
        if not t.get("built"):
            continue
        # A registry entry with no group (the root featured all-conflict-events)
        # takes the catalog's own hue rather than raising on HUES[None].
        group = t.get("group") or "catalog"
        glyph = GLYPHS.get(t["id"]) or GROUP_GLYPH[group]
        made.append(draw(t["id"], HUES[group], glyph))
    if "--sheet" in sys.argv:
        sheet = Image.new("RGBA", (72 * len(made), 72), "white")
        for i, im in enumerate(made):
            sheet.paste(im, (i * 72 + 4, 4), im)
        p = ROOT / "staging" / "icon-sheet.png"
        p.parent.mkdir(parents=True, exist_ok=True)
        sheet.save(p)
        print(f"wrote {p}")
    print(f"wrote {len(made)} icons to {OUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
