from pathlib import Path

from .meta import (
    BASE, REPO, SOURCE, ORDER, COLLECTIONS, CATALOG_TAGLINE, BACKGROUND,
    browser_catalog, browser_collection, row_count, columns,
)

RIGHTS = (
    "# Rights & Provenance\n\n"
    "Source data © Defence Intelligence of Ukraine (GUR), War & Sanctions portal "
    "(https://war-sanctions.gur.gov.ua). Redistributed here for sanctions-transparency "
    "and research purposes. No open license is asserted by the source; **all rights "
    "remain with GUR**. Attribution required. Permission/licensing outreach is in "
    "progress. Coordinates are GUR-provided and not independently verified. The "
    "masters table contains personal data — use it responsibly and lawfully.\n")

_PORTOLAN_META = (
    "license: other\n"
    "attribution: \"Defence Intelligence of Ukraine (GUR), War & Sanctions\"\n"
    "source_url: https://war-sanctions.gur.gov.ua/en/transport/shadow-fleet\n"
    "processing_notes: Scraped from GUR HTML; ports geocoded from embedded map.\n"
    "known_issues: Coverage limited to GUR listings; coordinates GUR-provided.\n")


def _fmt(n):
    return f"{n:,}"


def _links_line(name):
    """One-line set of markdown links for a collection."""
    tiled = COLLECTIONS[name]["tiled"]
    parts = [
        f"[folder]({BASE}/{name}/)",
        f"[GeoParquet]({BASE}/{name}/{name}.parquet)"
        if COLLECTIONS[name]["geo"] else f"[Parquet]({BASE}/{name}/{name}.parquet)",
    ]
    if tiled:
        parts.append(f"[PMTiles]({BASE}/{name}/{name}.pmtiles)")
    parts.append(f"[browse]({browser_collection(name)})")
    parts.append(f"[llms.txt]({BASE}/{name}/llms.txt)")
    parts.append(f"[collection.json]({BASE}/{name}/collection.json)")
    return " · ".join(parts)


def _schema_table(parquet, name):
    rows = columns(parquet, name)
    if not rows:
        return "_Schema unavailable._\n"
    out = ["| Column | Type | Description |", "|---|---|---|"]
    for cname, ctype, desc in rows:
        out.append(f"| `{cname}` | {ctype} | {desc} |")
    return "\n".join(out) + "\n"


# --- root README ---------------------------------------------------------

def _overview_table(counts):
    out = [
        "| Collection | Rows | Geometry | What it is |",
        "|---|---:|---|---|",
    ]
    for name in ORDER:
        c = COLLECTIONS[name]
        geom = c["geom"].split(" — ")[0] if c["geom"] else "—"
        out.append(
            f"| [{c['emoji']} {name}](#{name}) "
            f"| {_fmt(counts[name])} | {geom} | {c['short']} |")
    return "\n".join(out) + "\n"


def _collection_section(name, parquet):
    c = COLLECTIONS[name]
    parts = [
        f"### {name}",
        "",
        f"{c['emoji']} **{_fmt(row_count(parquet))} rows**"
        + (f" · Geometry: {c['geom']}" if c["geom"] else " · non-spatial")
        + (" · PMTiles tileset" if c["tiled"] else ""),
        "",
        c["desc"],
        "",
        c["detail"],
        "",
        _links_line(name),
        "",
        "<details><summary>Schema</summary>",
        "",
        _schema_table(parquet, name),
        "</details>",
        "",
        "```sql",
        c["query"].format(base=BASE),
        "```",
        "",
    ]
    return "\n".join(parts)


def _root_readme(table_paths):
    counts = {n: row_count(table_paths[n]) for n in ORDER}
    total_v, total_p, total_visits = counts["vessels"], counts["ports"], counts["visits"]
    parts = [
        "# GUR Shadow Fleet Catalog",
        "",
        CATALOG_TAGLINE,
        "",
        f"- \U0001F30D **Live data:** <{BASE}/>",
        f"- \U0001F9ED **Browse the catalog:** [Portolan browser]({browser_catalog()})",
        f"- \U0001F916 **For AI agents:** [`llms.txt`]({BASE}/llms.txt)",
        f"- ⚖️ **Rights & provenance:** [`RIGHTS.md`]({BASE}/RIGHTS.md)",
        f"- \U0001F517 **Original source:** [GUR War & Sanctions]({SOURCE})",
        "",
        "## Background",
        "",
        BACKGROUND,
        "",
        "This catalog captures that portal as five linked, cloud-native tables — "
        f"**{_fmt(total_v)} vessels**, **{_fmt(total_p)} ports**, "
        f"**{_fmt(total_visits)} port calls**, plus their companies and masters — "
        "as GeoParquet (with PMTiles for the mappable ones) and plain Parquet, "
        "described with STAC metadata so they can be queried in place with DuckDB or "
        "browsed online without a download.",
        "",
        "## Collections",
        "",
        _overview_table(counts),
        "",
        "\n".join(_collection_section(n, table_paths[n]) for n in ORDER),
        "## Accessing the data",
        "",
        "Every table is a single Parquet file you can query directly over HTTP with "
        "[DuckDB](https://duckdb.org) — no download step. The spatial tables "
        "(`vessels`, `ports`, `visits`) are GeoParquet; `ports` and `visits` also ship "
        "as [PMTiles](https://docs.protomaps.com/pmtiles/) for web maps.",
        "",
        "```sql",
        "INSTALL spatial; LOAD spatial;",
        "",
        "-- Vessels sanctioned by both the EU and the US, with their owner company",
        "SELECT v.name, v.imo, v.flag_current, v.dwt,",
        "       json_extract_string(v.ship_owner, '$.name') AS owner",
        f"FROM read_parquet('{BASE}/vessels/vessels.parquet') v",
        "WHERE v.sanctioned_eu AND v.sanctioned_us",
        "ORDER BY v.dwt DESC;",
        "",
        "-- Busiest Russian ports by number of shadow-fleet calls",
        "SELECT port_name, count(*) AS calls",
        f"FROM read_parquet('{BASE}/visits/visits.parquet')",
        "WHERE is_russian",
        "GROUP BY port_name ORDER BY calls DESC LIMIT 10;",
        "```",
        "",
        "See the per-collection [`llms.txt`](#collections) files for join keys and more "
        "examples, or open the [Portolan browser]("
        + browser_catalog() + ") to explore interactively.",
        "",
        "## Rights & provenance",
        "",
        RIGHTS.split("\n\n", 1)[1],  # drop the duplicate heading
    ]
    return "\n".join(parts).rstrip() + "\n"


# --- root llms.txt -------------------------------------------------------

def _root_llms(table_paths):
    counts = {n: row_count(table_paths[n]) for n in ORDER}
    lines = [
        "# GUR Shadow Fleet Catalog",
        "",
        CATALOG_TAGLINE,
        "",
        f"Base URL: {BASE}/",
        f"Root catalog: {BASE}/catalog.json",
        f"Portolan browser: {browser_catalog()}",
        f"Source: {SOURCE}",
        "",
        "## What this is",
        "",
        "Ukraine's Defence Intelligence (GUR) tracks the ~1,400 ageing tankers that "
        "move sanctioned Russian and Iranian oil outside Western oversight — the "
        "\"shadow fleet\". This catalog mirrors that registry as five linked, "
        "cloud-native tables. No open license is asserted; all rights remain with GUR "
        "(see RIGHTS.md). The masters table holds personal data.",
        "",
        "## Collections",
        "",
    ]
    for name in ORDER:
        c = COLLECTIONS[name]
        fmt = "GeoParquet + PMTiles" if c["tiled"] else (
            "GeoParquet" if c["geo"] else "Parquet")
        lines.append(
            f"- `{name}/{name}.parquet` ({fmt}, {counts[name]:,} rows) — {c['short']}")
    lines += [
        "",
        "## Joins",
        "",
        "- visits.imo → vessels.imo (many-to-one)",
        "- visits.port_id → ports.port_id (many-to-one)",
        "- masters.vessel_gur_id → vessels.gur_id (many-to-one)",
        "- json_extract_string(vessels.ship_owner,'$.company_imo') → "
        "companies.company_imo (also commercial_manager, safety_manager)",
        "",
        "## Query (DuckDB)",
        "",
        "```sql",
        "INSTALL spatial; LOAD spatial;",
        "SELECT name, imo, flag_current, dwt, category",
        f"FROM read_parquet('{BASE}/vessels/vessels.parquet')",
        "WHERE sanctioned_eu",
        "ORDER BY dwt DESC LIMIT 10;",
        "```",
        "",
        "Each collection folder has its own llms.txt with a schema summary and "
        "example query.",
    ]
    return "\n".join(lines) + "\n"


# --- per-collection llms.txt --------------------------------------------

def _collection_llms(name, parquet):
    c = COLLECTIONS[name]
    fmt = "GeoParquet + PMTiles" if c["tiled"] else (
        "GeoParquet" if c["geo"] else "Parquet")
    cols = columns(parquet, name)
    lines = [
        f"# GUR Shadow Fleet — {c['title']}",
        "",
        c["desc"],
        "",
        f"Format: {fmt} · Rows: {row_count(parquet):,}",
        f"Data: {BASE}/{name}/{name}.parquet",
        f"Collection: {BASE}/{name}/collection.json",
        f"Browser: {browser_collection(name)}",
    ]
    if c["tiled"]:
        lines.append(f"Tiles: {BASE}/{name}/{name}.pmtiles")
    lines += ["", "## Columns", ""]
    for cname, ctype, desc in cols:
        lines.append(f"- `{cname}` ({ctype})" + (f" — {desc}" if desc else ""))
    lines += [
        "",
        "## Query (DuckDB)",
        "",
        "```sql",
        "INSTALL spatial; LOAD spatial;",
        c["query"].format(base=BASE),
        "```",
        "",
        "Rights: © GUR, War & Sanctions portal — no open license asserted "
        "(see ../RIGHTS.md).",
    ]
    return "\n".join(lines) + "\n"


# --- per-collection README ----------------------------------------------

def _collection_readme(name, parquet):
    c = COLLECTIONS[name]
    parts = [
        f"# {c['emoji']} GUR Shadow Fleet — {c['title']}",
        "",
        f"**{row_count(parquet):,} rows**"
        + (f" · Geometry: {c['geom']}" if c["geom"] else " · non-spatial")
        + (" · PMTiles tileset" if c["tiled"] else ""),
        "",
        c["desc"],
        "",
        c["detail"],
        "",
        _links_line(name),
        "",
        f"[⬆ Back to the catalog]({BASE}/) · "
        f"[Portolan browser]({browser_collection(name)}) · "
        f"[llms.txt]({BASE}/{name}/llms.txt)",
        "",
        "## Schema",
        "",
        _schema_table(parquet, name),
        "## Example query",
        "",
        "```sql",
        "INSTALL spatial; LOAD spatial;",
        c["query"].format(base=BASE),
        "```",
        "",
        "## Rights",
        "",
        "Source data © Defence Intelligence of Ukraine (GUR). No open license is "
        f"asserted — see [RIGHTS.md]({BASE}/RIGHTS.md).",
    ]
    return "\n".join(parts) + "\n"


def write_docs(catalog_dir, table_paths):
    catalog_dir = Path(catalog_dir)
    (catalog_dir / "RIGHTS.md").write_text(RIGHTS, encoding="utf-8")
    (catalog_dir / ".portolan").mkdir(exist_ok=True)
    (catalog_dir / ".portolan" / "metadata.yaml").write_text(
        _PORTOLAN_META, encoding="utf-8")
    (catalog_dir / "llms.txt").write_text(_root_llms(table_paths), encoding="utf-8")
    (catalog_dir / "README.md").write_text(_root_readme(table_paths), encoding="utf-8")
    for name in ORDER:
        d = catalog_dir / name
        d.mkdir(exist_ok=True)
        parquet = table_paths[name]
        (d / "llms.txt").write_text(_collection_llms(name, parquet), encoding="utf-8")
        (d / "README.md").write_text(_collection_readme(name, parquet), encoding="utf-8")
