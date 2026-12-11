"""Shared catalog copy & metadata.

Both ``docs.py`` (human READMEs + llms.txt) and ``stac.py`` (STAC
descriptions) import from here so the prose stays in one place and a rebuild
regenerates identical text.
"""
import duckdb

BASE = "https://data.source.coop/cholmes/gur-shadow-fleet"
REPO = "https://github.com/cholmes/gur-shadow-fleet"
SOURCE = "https://war-sanctions.gur.gov.ua/en/transport/shadow-fleet"
# Portolan browser is hash-routed against the absolute data URL (no scheme).
BROWSER = "https://browser.portolan-sdi.org/#/external/data.source.coop/cholmes/gur-shadow-fleet"

ORDER = ["vessels", "ports", "visits", "companies", "masters"]

def browser_catalog():
    return f"{BROWSER}/catalog.json"

def browser_collection(name):
    return f"{BROWSER}/{name}/collection.json"

# --- catalog-level prose -------------------------------------------------

CATALOG_TAGLINE = (
    "A cloud-native catalog of Russia's maritime sanctions-evasion (“shadow”) "
    "fleet, built from Ukraine's Defence Intelligence (GUR) War & Sanctions portal."
)

# Background facts, drawn from the GUR source page. Reused in the root README
# and (condensed) in the root llms.txt.
BACKGROUND = (
    "Ukraine's Defence Intelligence (GUR) publishes the "
    "[War & Sanctions portal](https://war-sanctions.gur.gov.ua) to document the "
    "networks Russia uses to evade international sanctions. The **shadow fleet** "
    "(also “dark” or “ghost” fleet) is the armada of mostly ageing tankers "
    "used to move sanctioned Russian and Iranian oil outside Western oversight and "
    "the G7 oil price cap. GUR counts roughly **1,400 vessels — about 17% of the "
    "world's oil-tanker fleet, over 100 million DWT combined**.\n\n"
    "These ships share a recognisable pattern: flags of convenience, opaque "
    "single-vessel shell owners in jurisdictions like Hong Kong and the Seychelles, "
    "frequent name and flag changes, missing or dubious P&I insurance, and "
    "**AIS transponders switched off** to hide calls at Russian terminals. GUR links "
    "the fleet to **more than 50 incidents from the Danish Straits to Malaysia** "
    "since 2022, and warns of the environmental risk these poorly-maintained vessels "
    "pose in crowded sea lanes."
)

# --- per-collection metadata --------------------------------------------
# ``desc``   : 2-3 sentence description used in collection.json + README intro.
# ``short``  : one-liner for the overview table.
# ``detail`` : extra markdown paragraph(s) shown only in the README section.
# ``geom``   : geometry description ("" for non-spatial).
# ``query``  : example DuckDB SQL ({base} is substituted).

COLLECTIONS = {
    "vessels": {
        "emoji": "\U0001F6A2",  # ship
        "title": "Vessels",
        "geo": True,
        "tiled": False,
        "geom": "MultiPoint — the ports each vessel is recorded as having visited",
        "short": "The core registry: one row per shadow-fleet tanker.",
        "desc": (
            "The core registry — one row per tanker GUR has flagged as part of the "
            "shadow fleet (~1,400 vessels). Each record carries vessel identity (IMO, "
            "MMSI, call sign, current and former names and flags), technical specs "
            "(type, length, gross tonnage, deadweight, build year and shipyard), the "
            "sanctions imposed and by whom, operational red flags (AIS shutdowns, calls "
            "at Russian ports, false identification data), and nested owner / "
            "commercial-manager / safety-manager company details. The geometry is a "
            "MultiPoint of the ports the vessel has visited."
        ),
        "detail": (
            "Per-jurisdiction booleans (`sanctioned_eu`, `sanctioned_us`, "
            "`sanctioned_uk`, `sanctioned_ua`, `sanctioned_ch`, `sanctioned_ca`) make it "
            "easy to filter by who has designated a vessel, while `sanctioned_by` keeps "
            "the raw authority list. The `ship_owner`, `commercial_manager` and "
            "`safety_manager` columns are JSON objects holding a company name, IMO and "
            "country — pull fields with `json_extract_string(...)` and match their "
            "`company_imo` against the **companies** table. `visited_port_ids` links to "
            "**ports** / **visits**, and `gur_id` links to **masters**."
        ),
        "query": (
            "-- Largest EU-sanctioned tankers\n"
            "SELECT name, imo, flag_current, vessel_type, dwt\n"
            "FROM read_parquet('{base}/vessels/vessels.parquet')\n"
            "WHERE sanctioned_eu\n"
            "ORDER BY dwt DESC\n"
            "LIMIT 10;"
        ),
    },
    "ports": {
        "emoji": "⚓",  # anchor
        "title": "Ports",
        "geo": True,
        "tiled": True,
        "geom": "Point — the port location",
        "short": "Ports and terminals visited by shadow-fleet vessels.",
        "desc": (
            "One row per port or terminal that at least one shadow-fleet vessel is "
            "recorded as having called at (~1,240 locations), geocoded to a point from "
            "GUR's embedded map. Each port carries its country, a flag for whether it "
            "lies in Russia (`is_russian`), and the count and IMO list of the vessels "
            "that visited. Also published as a PMTiles tileset for web mapping."
        ),
        "detail": (
            "Use `vessel_count` to find the busiest hubs, or `is_russian` to isolate "
            "loading terminals inside Russia. Join `port_id` to the **visits** and "
            "**vessels** tables to expand the vessel lists."
        ),
        "query": (
            "-- Busiest ports outside Russia\n"
            "SELECT name, country, vessel_count\n"
            "FROM read_parquet('{base}/ports/ports.parquet')\n"
            "WHERE NOT is_russian\n"
            "ORDER BY vessel_count DESC\n"
            "LIMIT 10;"
        ),
    },
    "visits": {
        "emoji": "\U0001F9ED",  # compass
        "title": "Visits",
        "geo": True,
        "tiled": True,
        "geom": "Point — the visited port location",
        "short": "The vessel↔port edge list: one row per recorded port call.",
        "desc": (
            "The many-to-many link between vessels and ports — one row per recorded "
            "port call (~19,700 edges). Each row carries the vessel (IMO, GUR id, name), "
            "the port (id, name, country, Russian flag) and the port's point geometry, "
            "so it maps directly. Join to **vessels** on `imo` and to **ports** on "
            "`port_id`. Also published as PMTiles."
        ),
        "detail": (
            "This is the table to query for movement patterns: which vessels touched a "
            "given port, how many calls a vessel made, or the share of calls landing at "
            "Russian terminals (`is_russian`)."
        ),
        "query": (
            "-- Every port call by one vessel (by IMO string)\n"
            "SELECT vessel_name, port_name, port_country, is_russian\n"
            "FROM read_parquet('{base}/visits/visits.parquet')\n"
            "WHERE imo = '9261657';"
        ),
    },
    "companies": {
        "emoji": "\U0001F3E2",  # office building
        "title": "Companies",
        "geo": False,
        "tiled": False,
        "geom": "",
        "short": "Ownership & management companies tied to the fleet.",
        "desc": (
            "One row per company (~1,500) that appears as a ship owner, commercial "
            "manager or safety manager of a shadow-fleet vessel — typically the "
            "single-vessel shell structures in jurisdictions like Hong Kong and the "
            "Seychelles that obscure beneficial ownership. Carries the company IMO id, "
            "name, country, the role(s) it plays and the vessels it is tied to. "
            "Non-spatial plain Parquet."
        ),
        "detail": (
            "Join `company_imo` back to the nested `ship_owner` / `commercial_manager` / "
            "`safety_manager` structs in **vessels**. `roles` is a JSON array because a "
            "company can play more than one role across the fleet."
        ),
        "query": (
            "-- Companies tied to the most vessels\n"
            "SELECT name, country, roles, vessel_count\n"
            "FROM read_parquet('{base}/companies/companies.parquet')\n"
            "ORDER BY vessel_count DESC\n"
            "LIMIT 10;"
        ),
    },
    "masters": {
        "emoji": "\U0001F464",  # person
        "title": "Masters",
        "geo": False,
        "tiled": False,
        "geom": "",
        "short": "Ship masters (captains) named in connection with the fleet.",
        "desc": (
            "One row per ship master (captain) GUR names in connection with a "
            "shadow-fleet vessel (534 individuals), with name, date of birth, tax id "
            "(TIN), citizenship and the vessel they command (name, GUR id, IMO). This is "
            "personal data published by GUR — handle it accordingly. Non-spatial plain "
            "Parquet; join to **vessels** on `vessel_imo` / `vessel_gur_id`."
        ),
        "detail": (
            "Grouping by `citizenship` shows which nationalities crew the fleet; joining "
            "to **vessels** attaches each master to the tanker's sanctions and ownership "
            "context."
        ),
        "query": (
            "-- Masters grouped by citizenship\n"
            "SELECT citizenship, count(*) AS masters\n"
            "FROM read_parquet('{base}/masters/masters.parquet')\n"
            "GROUP BY citizenship\n"
            "ORDER BY masters DESC;"
        ),
    },
}

COLUMN_DESCRIPTIONS = {
    # vessel-level fields
    "imo": "IMO vessel identifier number",
    "gur_id": "GUR internal vessel ID",
    "name": "Vessel name as listed in GUR",
    "updated_date": "Date GUR last updated the vessel record",
    "flag_current": "Current flag state",
    "mmsi": "Maritime Mobile Service Identity number",
    "call_sign": "Vessel radio call sign",
    "vessel_type": "Type of vessel (e.g. crude oil tanker, bunkering tanker)",
    "length_m": "Vessel length in metres",
    "gross_tonnage": "Gross tonnage",
    "dwt": "Deadweight tonnage",
    "build_year": "Year the vessel was built",
    "builder": "Shipyard that built the vessel",
    "builder_country": "Country where the vessel was built",
    "former_names": "Previous vessel names (JSON array)",
    "former_flags": "Previous flag states (JSON array)",
    "category": "GUR risk category (JSON)",
    "p_and_i_club": "P&I Club providing liability insurance",
    "sanctions": "Raw sanctions text from GUR (JSON)",
    "sanctioned_by": "List of sanctioning authorities (JSON array)",
    "sanctioned_eu": "Sanctioned by the EU",
    "sanctioned_us": "Sanctioned by the USA",
    "sanctioned_uk": "Sanctioned by the UK",
    "sanctioned_ua": "Sanctioned by Ukraine",
    "sanctioned_ch": "Sanctioned by Switzerland",
    "sanctioned_ca": "Sanctioned by Canada",
    "sanctions_lifted": "Whether sanctions have been lifted",
    "ais_shutdown": "Whether the AIS transponder has been shut off",
    "calling_at_russian_ports": "Whether the vessel calls at Russian ports",
    "visited_ports": "Ports visited, with coordinates (JSON array)",
    "visited_port_ids": "Port IDs visited (JSON array)",
    "false_data": "False identification data used by the vessel (JSON)",
    "ship_owner": "Ship owner: name, company IMO, country, date (JSON object)",
    "commercial_manager": "Commercial manager: name, company IMO, country, date (JSON object)",
    "safety_manager": "Safety manager: name, company IMO, country, date (JSON object)",
    "shadow_fleet": "Whether the vessel is in the shadow fleet",
    "description": "Vessel description from GUR",
    "web_links": "External web links from the GUR page (JSON array)",
    "photo_url": "URL to a vessel photo",
    "source_url": "URL of the GUR source page for this record",
    "scrape_date": "Date the GUR page was scraped (ISO 8601)",
    "geometry": "Point/MultiPoint geometry (WGS84)",
    # port fields
    "port_id": "Unique port identifier",
    "country": "Country where the port / company is located",
    "is_russian": "Whether the port is in Russia",
    "lat": "Latitude (WGS84)",
    "lng": "Longitude (WGS84)",
    # visit / port fields
    "vessel_count": "Number of distinct vessels linked to this row",
    "vessel_imos": "IMO numbers of the linked vessels (JSON array)",
    "vessel_gur_id": "GUR ID of the vessel",
    "vessel_name": "Name of the vessel",
    "port_name": "Name of the port visited",
    "port_country": "Country of the port visited",
    # company fields
    "company_imo": "IMO company identifier",
    "roles": "Company roles: owner, manager, etc. (JSON array)",
    # master fields
    "dob": "Date of birth of the ship master",
    "tin": "Tax identification number",
    "citizenship": "Citizenship of the ship master",
    "vessel_imo": "IMO number of the vessel the master commands",
}

# Per-collection descriptions for columns whose name is ambiguous across tables.
COLUMN_OVERRIDES = {
    "ports": {"name": "Port name"},
    "companies": {
        "name": "Company name",
        "vessel_count": "Number of vessels this company is linked to",
        "vessel_imos": "IMO numbers of the linked vessels (JSON array)",
    },
    "masters": {
        "name": "Ship master's full name",
        "source_url": "URL of the GUR source page for this master",
    },
}


def row_count(parquet):
    try:
        return duckdb.connect().execute(
            f"SELECT count(*) FROM read_parquet('{str(parquet)}')").fetchone()[0]
    except duckdb.InvalidInputException:
        return 0


def columns(parquet, name=None):
    """Return [(name, type, description), ...] for a Parquet file.

    Geometry's verbose CRS type is collapsed to ``geometry``; descriptions honour
    per-collection overrides when ``name`` is given.
    """
    con = duckdb.connect()
    try:
        rows = con.execute(
            f"DESCRIBE SELECT * FROM read_parquet('{str(parquet)}')").fetchall()
    except duckdb.InvalidInputException:
        return []
    ov = COLUMN_OVERRIDES.get(name, {})
    out = []
    for r in rows:
        col, typ = r[0], str(r[1]).lower()
        if typ.startswith("geometry"):
            typ = "geometry"
        out.append((col, typ, ov.get(col, COLUMN_DESCRIPTIONS.get(col, ""))))
    return out
