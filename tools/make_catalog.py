#!/usr/bin/env python3
"""Write the root catalog, the subcatalogs (one per theme group), and their docs.

Ported from maritime-data-catalog/tools/make_catalog.py, with the groupless-entry
handling taken from global-airports-catalog/tools/make_catalog.py, then extended for
this catalog's four collection modes and its fifth license class.

Subcatalogs are split by theme (tools/sources.json `groups`), because a reader
navigates by theme: "I need the shadow fleet". Licenses differ collection by
collection and are made prominent instead of structural: every collection carries a
`license_class` in the registry, every generated README carries a **Licenses**
section built from it, and every built collection carries a `license:<class>`
keyword (written by `osintcommon.write_collection`) plus an `osint:mode` field this
generator adds. Each collection lives at `catalog/<group>/<id>/`, except the one
featured entry point, `all-conflict-events`, which has no `group` in the registry
and publishes at the catalog root instead (the `all-airports` pattern in
global-airports-catalog).

Every registry entry starts `built: false` (docs/HANDOFF.md), so this generator
must run cleanly, and produce a complete, documented catalog, before a single
`catalog/<group>/<id>/collection.json` exists. The root "Which collection do I
want?" table and the Licenses tables therefore list every registry entry, built or
not; an unbuilt one is named in plain text with a link to its registry entry
(`osintcommon.unbuilt_ref`), never with a relative link that would 404. The
per-group Collections table and the AGENTS.md join tables list only what is
actually built, because only a built collection has real row counts and a real
query to run.

Run after any collection build:

    python3 tools/make_catalog.py
"""
from __future__ import annotations

import datetime as dt
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from osintcommon import (  # noqa: E402
    CATALOG, LICENSE_CLASSES, MODES, PORTOLAN_SCHEMA, PUBLIC_BASE, REPO, ROOT_TITLE, TOOLS,
    browser_url, coll_path, entry, has_data, icon_link, license_class, mode, nav_markdown,
    navigation_links, registry, unbuilt_ref,
)

TITLE = ROOT_TITLE
CATALOG_ID = "osint-catalog"
DESCRIPTION = (
    "Open-source-intelligence geodata for conflict and political violence, converted to "
    "cloud-native GeoParquet, PMTiles and Cloud-Optimized GeoTIFF, so a reported event can be "
    "joined to everything else that happened near it. The groups: conflict events (UCDP GED and "
    "Candidate, POLECAT, the Crowd Counting Consortium, VIEWS forecasts), the GDELT 2.0 event "
    "archive, the shadow fleet and sanctions lists (GUR, OFAC, the UK), satellite damage "
    "assessments (UNOSAT slices), OSINT investigations (Bellingcat, CIR Sudan Witness, "
    "GeoConfirmed, ICIJ Offshore Leaks), frontlines (DeepStateMap, ISW, both link-only), and "
    "conflict signals (a FIRMS fire-detection slice, Ukraine air-raid alerts). A reference group "
    "holds no data of its own: it points at the upstream Portolan catalogs this one joins to. "
    "Four collection modes state how a collection got here: `mirror`, `slice` of an upstream "
    "Portolan catalog, `reference` to one, or `link-only` when a producer's terms forbid "
    "mirroring. Licenses differ by collection, from public domain to a producer's own "
    "rights-reserved terms; the Licenses section below tabulates every one. The "
    "[agent guide](AGENTS.md) documents the join patterns and the rules every collection follows."
)

# The root catalog and the root README both open with this, so a reader who wants one
# answer does not have to judge every collection first.
START_HEADING = "Which collection do I want?"
LICENSE_HEADING = "Licenses"
MODE_HEADING = "Collection modes"


# --------------------------------------------------------------------------------
# Registry helpers that are safe for a groupless collection. osintcommon.coll_path()
# and osintcommon.group() both read entry(cid)["group"] and assume it is a group
# slug; this catalog's featured entry point, `all-conflict-events`, has no group
# (tools/sources.d/_featured.json: "group": null), so both raise or misbehave on it.
# osintcommon.coll_path() is groupless-safe, so this file uses it directly.
# A registry entry with no `group` publishes at the catalog root.
def cid_group(cid: str) -> str | None:
    return entry(cid).get("group")


def cpath(cid: str) -> str:
    """`<group>/<id>`, or just `<id>` for a collection with no group."""
    return coll_path(cid)


def registry_file_map() -> dict[str, str]:
    """collection id -> the tools/sources.d/<file>.json it was read from.

    osintcommon.registry() merges every sources.d file into one list and does not
    keep which file each entry came from, but osintcommon.unbuilt_ref() needs the
    file name to link an unbuilt collection's registry entry on GitHub. This walks
    the same files registry() does, in the same order, to rebuild that mapping.
    """
    out: dict[str, str] = {}
    for path in sorted((TOOLS / "sources.d").glob("*.json")):
        for c in json.loads(path.read_text()).get("collections", []):
            out[c["id"]] = path.name
    return out


def main() -> int:
    reg = registry()
    groups = reg["groups"]
    all_entries = reg["collections"]
    files = registry_file_map()

    def is_built(cid: str) -> bool:
        return (CATALOG / cpath(cid) / "collection.json").exists()

    built_entries = [t for t in all_entries if is_built(t["id"])]
    colls = {t["id"]: json.loads((CATALOG / cpath(t["id"]) / "collection.json").read_text())
             for t in built_entries}

    # Every built collection carries `osint:mode`, so a test or the data browser can
    # tell a `mirror` collection from a `reference` one without re-reading the
    # registry (AGENTS.md "Three collection modes"). No per-collection builder exists
    # yet to set this field itself, so this generator is the one place that adds and
    # keeps it current. It rewrites only this one key on an already-written
    # collection.json and leaves every other field untouched, including a slice's
    # `derived_from` link and `processing_notes`: this is an update, never a rewrite
    # from scratch, and it never runs against a collection that has no collection.json.
    for t in built_entries:
        cid = t["id"]
        wanted = mode(cid)
        if colls[cid].get("osint:mode") != wanted:
            colls[cid]["osint:mode"] = wanted
            (CATALOG / cpath(cid) / "collection.json").write_text(
                json.dumps(colls[cid], indent=2, ensure_ascii=False) + "\n")

    root_level = [t for t in all_entries if not t.get("group")]
    by_group_all = {g["slug"]: [t for t in all_entries if t.get("group") == g["slug"]] for g in groups}
    by_group_built = {g["slug"]: [t for t in built_entries if t.get("group") == g["slug"]] for g in groups}
    root_level_built = [t for t in root_level if t["id"] in colls]
    group_title = {g["slug"]: g["title"] for g in groups}

    updated = max((c["updated"] for c in colls.values()), default=None) or \
        dt.datetime.now(dt.timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")
    total_rows = sum(c.get("table:row_count") or 0 for c in colls.values())

    # ---------------- per-collection helpers, safe before anything is built -------
    def data_name(cid):
        asset = colls[cid]["assets"].get("data")
        return Path(asset["href"]).name if asset else None

    def data_url(cid):
        """The published GeoParquet/COG path, or why there is none.

        `has_data()` is the branch: a `reference` or `link-only` collection is never
        expected to carry a data asset at all, while a `mirror` or `slice` collection
        that has none yet is simply a build the data step has not finished.
        """
        if not has_data(cid):
            return f"none (`{mode(cid)}`)"
        name = data_name(cid)
        return f"`{PUBLIC_BASE}/{cpath(cid)}/{name}`" if name else "pending (data step not finished)"

    def rows_of(cid):
        if not has_data(cid):
            return "—"
        n = colls[cid].get("table:row_count")
        return f"{n:,}" if n is not None else "—"

    def lic(cid):
        """A license link, best effort. license_title/license_url are filled in, and
        verified against the producer's own page, by the collection's builder
        (BUILDER_BRIEF "Inputs every builder must read"); an entry that has not been
        built yet usually lacks them, so this falls back to whatever the draft
        registry already states rather than guessing."""
        t = entry(cid)
        if t.get("license_title") and t.get("license_url"):
            return f"[{t['license_title']}]({t['license_url']})"
        if t.get("license_url"):
            return f"[license]({t['license_url']})"
        return t.get("license") or "—"

    def coll_label(cid):
        """A markdown cell naming one collection: linked when built, otherwise a
        plain-text reference to its registry entry. A relative link to an unbuilt
        collection's README or collection.json 404s everywhere a reader might open
        it (osintcommon.unbuilt_ref), so this never emits one.
        """
        if cid in colls:
            return f"[{colls[cid]['title']}]({browser_url(cpath(cid) + '/collection.json')})"
        return unbuilt_ref(cid, files[cid])

    def use_it_for(cid):
        """What a row is and when a reader wants it, for the root index table.

        A featured collection's `when` (tools/sources.json) already says both. Any
        other collection states only what its own registry entry gives
        (`source_name`, `join_role`, `geometry`, `release`); an entry with none of
        those yields an empty cell, never an invented sentence.
        """
        when = next((f["when"] for f in reg.get("featured", []) if f["id"] == cid), None)
        if when:
            return when
        t = entry(cid)
        bits = []
        if t.get("source_name"):
            bits.append(t["source_name"])
        if t.get("join_role"):
            bits.append(t["join_role"])
        if t.get("geometry"):
            bits.append(f"{t['geometry']} geometry")
        if t.get("release"):
            bits.append(f"release {t['release']}")
        return "; ".join(bits)

    def coll_row(t):
        """One row of a built-only Collections table. Doc links go to GitHub
        (REPO), not to a path relative to the calling document, so this same row
        renders correctly in the root README and in every group README alike."""
        cid = t["id"]
        docs = cpath(cid)
        return (f"| [{colls[cid]['title']}]({browser_url(docs + '/collection.json')}) | "
                f"[{t['source_name']}]({t['source_page']}) | {lic(cid)} | "
                f"`{license_class(cid)}` | {rows_of(cid)} | "
                f"[README]({REPO}/blob/main/catalog/{docs}/README.md) · "
                f"[agent guide]({REPO}/blob/main/catalog/{docs}/AGENTS.md) |")

    COLL_HEAD = ("| Collection | Source | License | Class | Rows | Docs |\n"
                 "|---|---|---|---|---:|---|")
    NONE_BUILT_ROW = "| *none built yet* | — | — | — | — | — |"

    def collections_block(members_built: list[dict]) -> str:
        rows = "\n".join(coll_row(t) for t in members_built) if members_built else NONE_BUILT_ROW
        return f"{COLL_HEAD}\n{rows}"

    def planned_block(members_all: list[dict]) -> str:
        """A plain list of this group's registry entries that are not built yet,
        so a reader (or this generator's own test run) can see the full plan even
        when the Collections table above is empty or partial."""
        planned = [t for t in members_all if t["id"] not in colls]
        if not planned:
            return ""
        lines = "\n".join(
            f"- {coll_label(t['id'])}, `{mode(t['id'])}`, `{license_class(t['id'])}`"
            for t in planned)
        return f"""
### Planned, not yet built

{lines}
"""

    def licenses_section(members: list[dict]) -> str:
        """The **Licenses** section: what every class means, then a table of every
        collection in `members` with its group, its license and its class
        (AGENTS.md "Licenses: prominent, not structural"). `members` lists every
        registry entry, built or not, because the license class a collection will
        carry is fixed by the registry long before a builder runs. The classes and
        their meanings come from `osintcommon.LICENSE_CLASSES`, so they are stated
        in one place only; adding a class there (as `rights-reserved` already was)
        needs no change here.
        """
        classes = "\n".join(f"| `license:{cls}` | {meaning} |" for cls, meaning in LICENSE_CLASSES.items())
        rows = "\n".join(
            f"| {coll_label(t['id'])} | {group_title.get(t.get('group'), '— (root)')} | "
            f"{lic(t['id'])} | `{license_class(t['id'])}` |"
            for t in members)
        return f"""## {LICENSE_HEADING}

There is no single license. A collection's own terms govern its use, and combining
collections combines their obligations. Every built collection states its license in
`license`, in its README, in a `rel: license` link, and as a `license:<class>` keyword:

| Keyword | What it means |
|---|---|
{classes}

A `link-only` collection carries no data at all: it holds the metadata, a link to the
producer's own page, and a link to the open alternative in this catalog, if there is one.
An entry not yet built still carries its `license_class` in the registry, so the table
below lists every planned collection, not only what exists today.

| Collection | Group | License | Class |
|---|---|---|---|
{rows}
"""

    def modes_section() -> str:
        """What each collection mode means, and how many of the catalog's planned
        collections use it (AGENTS.md "Three collection modes"). Parallels
        `licenses_section`: the meanings have one home, `osintcommon.MODES`."""
        rows = "\n".join(f"| `{m}` | {meaning} |" for m, meaning in MODES.items())
        counts = {m: sum(1 for t in all_entries if t["mode"] == m) for m in MODES}
        return f"""## {MODE_HEADING}

Every collection has a mode, stated in the registry and carried on its built
`collection.json` as `osint:mode`. Only `mirror` and `slice` carry data assets
(`osintcommon.has_data`); `reference` and `link-only` are metadata and links only.

| Mode | What it means |
|---|---|
{rows}

Of the {len(all_entries)} collections this catalog's registry currently plans: """ + ", ".join(
            f"`{m}` ({n})" for m, n in counts.items() if n) + "."

    # ---------------- subcatalogs: one per group, always written -------------------
    # Every group in tools/sources.json gets a subcatalog page even with zero built
    # members, so the whole catalog can be generated and read before any collection
    # is built (docs/HANDOFF.md "Status: scaffold only").
    for g in groups:
        slug = g["slug"]
        members_built = by_group_built[slug]
        members_all = by_group_all[slug]
        rel = f"{slug}/catalog.json"
        links = [
            {"rel": "root", "href": "../catalog.json", "type": "application/json", "title": TITLE},
            {"rel": "parent", "href": "../catalog.json", "type": "application/json", "title": TITLE},
            {"rel": "self", "href": f"{PUBLIC_BASE}/{rel}", "type": "application/json", "title": g["title"]},
            icon_link("../", slug, f"{g['title']} icon"),
            {"rel": "describedby", "href": "./README.md", "type": "text/markdown", "title": f"{g['title']} README"},
            {"rel": "agents", "href": "./AGENTS.md", "type": "text/markdown", "title": f"{g['title']} agent guide"},
            {"rel": "via", "href": g["source_page"], "type": "text/html", "title": f"{g['title']} (source)"},
            *navigation_links(rel, g["title"]),
        ]
        for t in members_built:
            links.append({"rel": "child", "href": f"./{t['id']}/collection.json",
                          "type": "application/json", "title": colls[t["id"]]["title"]})
        sub = {"type": "Catalog", "stac_version": "1.1.0", "stac_extensions": [PORTOLAN_SCHEMA],
               "id": slug, "title": g["title"], "description": g["description"],
               "updated": updated, "links": links}
        d = CATALOG / slug
        d.mkdir(parents=True, exist_ok=True)
        (d / "catalog.json").write_text(json.dumps(sub, indent=2, ensure_ascii=False) + "\n")

        others = "\n".join(
            f"- [{o['title']}](../{o['slug']}/README.md), {len(by_group_built[o['slug']])} built of "
            f"{len(by_group_all[o['slug']])} planned"
            for o in groups if o["slug"] != slug)
        (d / "README.md").write_text(f"""# {g['title']}

{nav_markdown(rel)}

{g['description']}

## Collections

{collections_block(members_built)}
{planned_block(members_all)}
Each built collection you can query in place over HTTP has a GeoParquet or COG file, a
PMTiles file for maps, and several map styles. Open one in the
[data browser]({browser_url(rel)}) to see the styles and download the files. A
`reference` or `link-only` collection has no files: see the Licenses section below.

{licenses_section(members_all)}
## The other groups

{others}

See the [catalog README](../README.md) for every collection, every license and every mode.
""")
        if members_built:
            agent_rows = "\n".join(
                f"| `{cpath(t['id'])}` | {colls[t['id']]['title']} | {colls[t['id']]['license']} | "
                f"`{license_class(t['id'])}` | `{mode(t['id'])}` | {rows_of(t['id'])} | {data_url(t['id'])} |"
                for t in members_built)
            example_id = cpath(members_built[0]["id"])
            example_line = (f"\nA collection id is its path from the catalog root, as the Portolan spec "
                            f"requires for a nested collection: `{example_id}`, not `{members_built[0]['id']}`.\n")
        else:
            agent_rows = "| *none built yet* | — | — | — | — | — | — |"
            example_line = "\nNo collection in this group is built yet.\n"
        (d / "AGENTS.md").write_text(f"""# AGENTS.md — {g['title']}

What this subcatalog holds. Column-level detail, join keys and tested queries are
in each collection's own `AGENTS.md`; rules that hold across the catalog are in the
[catalog agent guide](../AGENTS.md).

Self: `{PUBLIC_BASE}/{rel}`

| id | Collection | License | Class | Mode | Rows | Data file |
|---|---|---|---|---|---:|---|
{agent_rows}
{example_line}""")

    # ---------------- root ---------------------------------------------------------
    links = [
        {"rel": "self", "href": f"{PUBLIC_BASE}/catalog.json", "type": "application/json", "title": TITLE},
        {"rel": "root", "href": "./catalog.json", "type": "application/json", "title": TITLE},
        icon_link("./", "catalog", f"{TITLE} catalog icon"),
        {"rel": "describedby", "href": "./README.md", "type": "text/markdown", "title": "Catalog README"},
        {"rel": "agents", "href": "./AGENTS.md", "type": "text/markdown", "title": "Catalog agent guide"},
        *navigation_links("catalog.json", TITLE),
    ]
    # A groupless entry (today, only `all-conflict-events`) sits directly under the
    # root once built, so the root holds it as a `child`: the Portolan spec requires
    # a `child` link's target to sit directly under the object that holds it
    # (rashid PTL-LNK-006), and this collection's published path is the root itself,
    # not a group subcatalog (the `all-airports` pattern in global-airports-catalog).
    for t_ in root_level_built:
        links.append({"rel": "child", "href": f"./{cpath(t_['id'])}/collection.json",
                      "type": "application/json", "title": colls[t_["id"]]["title"]})
    # A featured collection that lives in a group gets a `related` link instead,
    # because a `child` link there would not satisfy PTL-LNK-006.
    featured = [f for f in reg.get("featured", []) if f["id"] in colls]
    for f in featured:
        if f["id"] in {t_["id"] for t_ in root_level_built}:
            continue
        links.append({"rel": "related", "href": f"./{cpath(f['id'])}/collection.json",
                      "type": "application/json",
                      "title": f"Start here: {colls[f['id']]['title']}"})
    for g in groups:
        links.append({"rel": "child", "href": f"./{g['slug']}/catalog.json",
                      "type": "application/json", "title": g["title"]})

    # The description carries the license and mode spread too, so a reader seeing
    # this catalog's listing in a browser sees it without opening a README. Only
    # built collections are counted and linked here, because a STAC client can
    # follow a `related` link only to something that exists; the unbuilt roster in
    # full lives in the README's "Which collection do I want?" table instead.
    if built_entries:
        class_counts = {cls: sum(1 for t in built_entries if license_class(t["id"]) == cls)
                        for cls in LICENSE_CLASSES}
        mode_counts = {m: sum(1 for t in built_entries if mode(t["id"]) == m) for m in MODES}
        license_para = (
            f"### {LICENSE_HEADING} and {MODE_HEADING.lower()}\n\n"
            "Of the collections built so far: "
            + ", ".join(f"`license:{cls}` ({n})" for cls, n in class_counts.items() if n)
            + "; " + ", ".join(f"`{m}` ({n})" for m, n in mode_counts.items() if n)
            + ". The [catalog README](README.md) tables every planned collection with its "
              "license, class and mode, built or not.")
    else:
        license_para = (
            f"### {LICENSE_HEADING} and {MODE_HEADING.lower()}\n\n"
            "No collection is built yet. The [catalog README](README.md) tables every "
            "collection this catalog's registry plans, with its license class and its mode.")
    start_para = "\n\n".join(
        f"- **[{colls[f['id']]['title']}]({browser_url(cpath(f['id']) + '/collection.json')})** "
        f"(`{cpath(f['id'])}`): {use_it_for(f['id'])}" for f in featured)
    description = DESCRIPTION
    if featured:
        description += (
            f"\n\n### {START_HEADING}\n\n"
            "The collections most analyses start with, once built. The groups below hold the "
            "full list, including every collection still to come.\n\n"
            f"{start_para}")
    description += f"\n\n{license_para}"
    cat = {"type": "Catalog", "stac_version": "1.1.0", "stac_extensions": [PORTOLAN_SCHEMA],
           "id": CATALOG_ID, "title": TITLE, "description": description,
           "updated": updated, "links": links}
    (CATALOG / "catalog.json").write_text(json.dumps(cat, indent=2, ensure_ascii=False) + "\n")

    # ---------------- root README ----------------------------------------------
    sections = "\n\n".join(
        f"### [{g['title']}]({g['slug']}/README.md)\n\n{collections_block(by_group_built[g['slug']])}"
        for g in groups)
    which_order = root_level + [t for g in groups for t in by_group_all[g["slug"]]]
    which_rows = "\n".join(
        f"| {coll_label(t['id'])} | {group_title.get(t.get('group'), '— (root)')} | "
        f"`{mode(t['id'])}` | `{license_class(t['id'])}` | {use_it_for(t['id'])} |"
        for t in which_order)
    assessed = reg.get("assessed_sources", [])
    assessed_rows = "\n".join(
        f"| [{a['name']}]({a['url']}) | {a['verdict']} | {a['reason']} |" for a in assessed)
    assessed_block = f"""## Sources assessed

Every open source considered for this catalog, and what was decided. The research
behind each verdict, with citations, is in
[docs/research]({REPO}/tree/main/docs/research) in the source repository.

| Source | Verdict | Reason |
|---|---|---|
{assessed_rows}
""" if assessed_rows else ""
    readme = f"""# {TITLE}

{nav_markdown('catalog.json')}

{DESCRIPTION}

{len(colls)} of {len(all_entries)} planned collections built, {total_rows:,} rows, across
{len(groups)} groups.

## {START_HEADING}

| Collection | Group | Mode | Class | Use it for |
|---|---|---|---|---|
{which_rows}

An unbuilt collection is linked to its registry entry rather than to a README or
collection.json that does not exist yet (`tools/sources.d/*.json`). The tables below,
one per group, list what is actually built today.

## Collections

{sections}

{licenses_section(all_entries)}
{modes_section()}
{assessed_block}
## Attribution

Each built collection names its producer in `providers` and states how it asks to be
cited. No producer endorses this catalog.

Catalog metadata, styles and tooling: Apache-2.0, maintained in
[{REPO.removeprefix('https://')}]({REPO}). Report a problem with the mirror in the
[issue tracker]({REPO}/issues); report a problem with a record to its producer, as
each collection's README explains.
"""
    (CATALOG / "README.md").write_text(readme)

    # ---------------- root AGENTS.md --------------------------------------------
    if built_entries:
        coll_rows = "\n".join(
            f"| `{cpath(t['id'])}` | {colls[t['id']]['title']} | {colls[t['id']]['license']} | "
            f"`{license_class(t['id'])}` | `{mode(t['id'])}` | {rows_of(t['id'])} | {data_url(t['id'])} |"
            for t in which_order if t["id"] in colls)
    else:
        coll_rows = "| *none built yet* | — | — | — | — | — | — |"
    queryable = [t for t in built_entries if has_data(t["id"]) and data_name(t["id"])]
    example = next((t for t in queryable if t["id"] == "all-conflict-events"),
                   queryable[0] if queryable else None)
    first = cpath(example["id"]) if example else None
    query_block = f"""
GeoParquet 2.0, CRS84 (longitude, latitude), native `geometry` plus a `bbox`
covering struct for 1.x readers, Hilbert-sorted, zstd. DuckDB reads it in
place over HTTP range requests:

```sql
SELECT *
FROM read_parquet('{PUBLIC_BASE}/{first}/{data_name(example['id'])}')
LIMIT 10;
```

The example reads whichever collection is built first, so it selects every
column rather than naming one. A collection's own AGENTS.md carries queries
written against its real columns.

The PMTiles files are for maps and carry a subset of columns; query the GeoParquet.
A raster asset is a Cloud-Optimized GeoTIFF: read it with GDAL or `ST_Read` and the
spatial extension, not with `read_parquet`. A `reference` or `link-only` collection
has no file to query at all; follow its `related`/`via` or `source` link instead.
""" if first else "\nNo queryable collection is built yet.\n"
    agents = f"""# AGENTS.md — {TITLE}

Guidance for AI agents and automated clients. Each collection's own `AGENTS.md`
has the column-level detail, join keys and tested queries; read it before querying
that collection.

Root: `{PUBLIC_BASE}/catalog.json`

## Shape

One subcatalog per theme ({', '.join(f'`{g["slug"]}`' for g in groups)}), and every
collection under its theme, except the featured entry point, which has no group and
sits at the catalog root. A collection id is its path from the root, for example
`{first or cpath(all_entries[0]['id'])}`.

| id | Collection | License | Class | Mode | Rows | Data file |
|---|---|---|---|---|---:|---|
{coll_rows}

## How to read it
{query_block}
## Rules that hold across the catalog

- **Licenses differ by collection.** Check the `license:<class>` keyword before you
  combine two collections (`open`, `share-alike`, `noncommercial`, `rights-reserved`,
  `link-only`). Joining a `share-alike` collection with another table can make the
  result a derivative database subject to the same terms. A `noncommercial`
  collection bars commercial use of anything derived from it. A `rights-reserved`
  collection is published with no license granted, for research, journalism and
  sanctions-compliance use, with a takedown contact; attribute the producer by name.
  A `link-only` collection has no data assets at all: follow its `source` link to
  the producer's own download, or its `related` link to the open alternative here.
  Not legal advice.
- **Modes differ by collection.** Check the `osint:mode` field: `mirror`, `slice` of
  an upstream Portolan catalog, `reference` to one, or `link-only`. Only `mirror`
  and `slice` carry data assets (`osintcommon.has_data`); `reference` and
  `link-only` are metadata and links only, by design, not because a build failed.
- **A slice names its upstream.** A `slice` collection carries a `derived_from`
  link to the upstream Portolan collection it was filtered from, and states the
  filter in `processing_notes`. The upstream's own STAC is the source of truth;
  rebuild or widen the slice by reading it, not by hardcoding a file list.
- **Event collections share a core.** `event_id`, `event_date` (DATE), `iso3`,
  `geo_precision` (`exact`, `locality`, `adm2`, `adm1`, `country`), `fatalities`
  where the source has it, `source_url` where the source has it.
  `all-conflict-events` is built from this core.
- **Geo precision is a first-class column.** Check `geo_precision` or the source's
  own precision code before treating a position as exact; a country- or
  province-centroid row is common in a machine-coded feed such as GDELT.
- **Positions are as reported and unverified by this catalog.** Do not use incident
  data to target, harass or identify a victim more precisely than the producer
  published it. Each collection's README states what it must not be used for.
- Columns marked *Derived.* in `table:columns` are computed by this catalog; all
  others are as published by the producer.
"""
    (CATALOG / "AGENTS.md").write_text(agents)
    print(f"wrote catalog.json with {len(groups)} subcatalog(s), {len(colls)} of "
          f"{len(all_entries)} planned collection(s) built, {total_rows:,} rows")
    return 0


if __name__ == "__main__":
    sys.exit(main())
