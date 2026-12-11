#!/usr/bin/env python3
"""Shared build steps for the three gur-* collections scraped from GUR's
'Aggressor's Military-Industrial Complex' and 'Components in weapons'
sections: gur-rostec, gur-unmanned-systems and gur-weapon-components.

Each collection comes from one listing section, walked page by page. A
builder calls `build_table(section, collection_id)` and gets the path and
row count of the published Parquet. Unlike the five transport collections
in gur_common.py, no detail page is visited: every field these three
tables carry is already on the listing-page card (tools/gur/parse_cards.py
documents this and the pages it was checked against).

None of the three has geometry: GUR gives each entity a country inside its
own description text at most, never a coordinate. All three are written
as a single zstd Parquet file with no spatial sort, the same choice
build_gur-companies.py and build_gur-masters.py make for their tables.

The scrape is cached. Every page is stored under
sources/gur-war-sanctions-mic/cache/ by URL hash (tools/gur/fetch.py),
separate from the five transport collections' own cache directory, so a
refetch here never disturbs their cached pages or vice versa. Pass
GUR_REFRESH=1 to refetch every page.
"""
from __future__ import annotations

import json
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import osintcommon as mc  # noqa: E402
from gur.scrape_cards import scrape_section  # noqa: E402

SOURCE_BASE = "https://war-sanctions.gur.gov.ua/en"
CACHE = mc.SOURCES / "gur-war-sanctions-mic" / "cache"
SCRAPED_DIR = mc.SOURCES / "gur-war-sanctions-mic"

# GUR's own section path for each collection.
SECTIONS: dict[str, str] = {
    "rostec": "rostec",
    "unmanned-systems": "uav/companies",
    "weapon-components": "components/companies",
}

# A non-spatial collection still needs a STAC spatial extent. The whole
# world is the honest answer; there is no geometry to compute a tighter
# one from (the same convention build_gur-companies.py and
# build_gur-masters.py use, from maritime-data-catalog's
# build_mmsi-mid-flag-states.py).
WORLD_BBOX = [-180.0, -90.0, 180.0, 90.0]

_CACHE: dict[str, list[dict]] = {}


def _scraped_path(name: str) -> Path:
    return SCRAPED_DIR / f"{name}.json"


def scraped(name: str) -> list[dict]:
    """The raw cards for one section, from its cached JSON when it exists,
    else a fresh scrape of every page of that section."""
    if name in _CACHE:
        return _CACHE[name]
    refresh = os.environ.get("GUR_REFRESH") == "1"
    path = _scraped_path(name)
    if path.exists() and not refresh:
        cards = json.loads(path.read_text("utf-8"))
    else:
        CACHE.mkdir(parents=True, exist_ok=True)
        cards = scrape_section(SECTIONS[name], CACHE, refresh=refresh)
        SCRAPED_DIR.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(cards, ensure_ascii=False, indent=1),
                         encoding="utf-8")
    _CACHE[name] = cards
    return cards


def _split_list(value: str | list[str] | None) -> list[str] | None:
    """A GUR field that is sometimes already a list (rendered as separate
    spans) and sometimes one string holding a comma-separated list
    (Sanctions, Sanction Jurisdictions, Weapons). Splits the string form on
    ", "; a value with no comma stays a single-item list.

    This can merge two names into one when a name itself contains ", ",
    which no name in the three sections checked on 2026-12-11 does. Each
    builder's README names this as a quirk.
    """
    if value is None:
        return None
    if isinstance(value, list):
        return value or None
    parts = [p.strip() for p in value.split(", ") if p.strip()]
    return parts or None


def _reg_tin(card: dict) -> tuple[str | None, str | None]:
    """Registration number and TIN, which rostec cards sometimes combine
    into one 'Registration Number / TIN' label and sometimes give as two
    separate labels, or just one of the two (tools/gur/parse_cards.py and
    the saved rostec.html cards checked on 2026-12-11 show all three
    forms)."""
    combined = card.get("Registration Number / TIN")
    if combined:
        if " / " in combined:
            reg, tin = combined.split(" / ", 1)
            return reg.strip() or None, tin.strip() or None
        return combined.strip() or None, None
    reg = card.get("Registration Number") or card.get("Registration number")
    tin = card.get("TIN")
    return reg, tin


def rows_rostec() -> list[dict]:
    out = []
    for c in scraped("rostec"):
        reg, tin = _reg_tin(c)
        out.append({
            "gur_id": c["gur_id"],
            "name": c.get("Name"),
            "registration_number": reg,
            "tin": tin,
            "sanctions": _split_list(c.get("Sanctions")),
            "description": c.get("description"),
            "photo_url": c.get("photo_url"),
            "source_url": c.get("source_url"),
            "scrape_date": mc.now_iso(),
        })
    return out


def rows_unmanned_systems() -> list[dict]:
    out = []
    for c in scraped("unmanned-systems"):
        out.append({
            "gur_id": c["gur_id"],
            "name": c.get("Name"),
            "tin": c.get("TIN"),
            "products": _split_list(c.get("Products")),
            "sanction_jurisdictions": _split_list(c.get("Sanction Jurisdictions")),
            "description": c.get("description"),
            "photo_url": c.get("photo_url"),
            "source_url": c.get("source_url"),
            "scrape_date": mc.now_iso(),
        })
    return out


def rows_weapon_components() -> list[dict]:
    out = []
    for c in scraped("weapon-components"):
        reg = c.get("Registration number") or c.get("Registration Number")
        out.append({
            "gur_id": c["gur_id"],
            "name": c.get("Name"),
            "registration_number": reg,
            "tin": c.get("TIN"),
            "weapons": _split_list(c.get("Weapons")),
            "description": c.get("description"),
            "photo_url": c.get("photo_url"),
            "source_url": c.get("source_url"),
            "scrape_date": mc.now_iso(),
        })
    return out


ROWS = {
    "rostec": rows_rostec,
    "unmanned-systems": rows_unmanned_systems,
    "weapon-components": rows_weapon_components,
}

JSON_COLUMNS = {
    "rostec": ["sanctions", "description"],
    "unmanned-systems": ["products", "sanction_jurisdictions", "description"],
    "weapon-components": ["weapons", "description"],
}


def build_table(name: str, collection_id: str) -> dict:
    """Write one table as zstd Parquet under staging and report its count.

    No geometry, so there is nothing to sort or run through
    `osintcommon.gpio_sort`. This mirrors build_gur-companies.py's and
    build_gur-masters.py's tabular path in gur_common.build_table.
    """
    import pandas as pd

    rs = ROWS[name]()
    out_dir = mc.publish_dir(collection_id)
    out_dir.mkdir(parents=True, exist_ok=True)
    final = out_dir / f"{collection_id}.parquet"

    df = pd.DataFrame(rs)
    for col in JSON_COLUMNS[name]:
        if col in df.columns:
            df[col] = df[col].apply(
                lambda x: json.dumps(x, ensure_ascii=False)
                if isinstance(x, (list, dict)) else x)
    df.to_parquet(final, index=False, compression="zstd")
    return {"path": final, "rows": len(df)}
