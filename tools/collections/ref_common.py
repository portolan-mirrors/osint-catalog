"""Shared helpers for the eight `reference` collections in the `reference` group.

AGENTS.md "Three collection modes": a `reference` collection carries no data of
its own. `collection.json`, README and AGENTS.md point at the upstream
Portolan collection (`rel: related` plus `rel: via`) and give a tested DuckDB
recipe that joins it to this catalog's own collections. Every builder here
passes `data_path=None`, `pmtiles_path=None`, `styles=[]`, `row_count=None`,
`columns=[]` and `primary_geometry=None` to `osintcommon.write_collection()`.

`osintcommon.write_collection()` now also calls `upstream_data_asset()`, which
reads an `upstream_data` object from each registry entry in
tools/sources.d/reference.json and adds a `data`-role asset pointing at the
upstream's own file with an absolute URL (rashid PTL-AST-007). That asset has
no `file:size` or `file:checksum`, because this catalog never downloaded the
file to measure it. osintcommon.write_readme() handles that case: an
asset whose roles include "external", or whose href is absolute, links
to its own href and prints "upstream" in place of a size. The
maintainer fixed it there on 2026-12-11, after this module first worked
around it with a copy of the template. The copy is gone.
"""
from __future__ import annotations

import json
import re
from pathlib import Path

import osintcommon as mc


def related_link(href: str, title: str) -> dict:
    """The `rel: related` link AGENTS.md asks for, alongside the `rel: via`
    link `write_collection()` already builds from the registry's
    `source_page`. Point both at the same upstream collection.json.
    """
    return {"rel": "related", "href": href, "type": "application/json", "title": title}


def write_reference_readme(collection_id: str, body_markdown: str) -> None:
    """The shared README writer.

    This was a copy of osintcommon.write_readme(), because that function
    raised KeyError on an upstream-hosted data asset with no file:size.
    osintcommon now handles that asset, so this delegates. Keeping one
    template means a change to the catalog README shape reaches these
    eight collections too.
    """
    mc.write_readme(collection_id, body_markdown)
