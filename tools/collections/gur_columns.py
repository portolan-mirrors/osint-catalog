"""Column documentation for the five gur-* collections, carried forward
from the v0.1 published metadata under docs/research/gur-v0.1-metadata/
and reconciled against the current parsers (tools/gur/parse_vessel.py,
tools/gur/parse_masters.py, tools/gur/derive.py) and the shared builder
(tools/collections/gur_common.py).

This module builds nothing and fetches nothing. It only hands a builder
the `table:columns` entries that `osintcommon.write_collection(columns=...)`
expects: a list of {"name", "type", "description"} dicts, one list per
table name.

Rules this module follows, from docs/BUILDER_BRIEF.md and AGENTS.md:

- Every description names the GUR field it comes from where the parser
  shows one, or says plainly that the meaning or value set is unverified.
- A description that starts with "Derived." is for a value this catalog
  computes, not one GUR publishes directly (osintcommon.HOST_PROVIDER
  promises this convention).
- `masters` never carries `dob` or `tin`. AGENTS.md "Personal data and
  safety" and docs/HANDOFF.md decision 2 require the drop, and
  tools/collections/gur_common.MASTER_DROP removes both fields before a
  row reaches staging or the catalog. The v0.1 metadata documented both
  columns. Those two entries are left out here, not carried forward.
- v0.1 also documented a `masters.vessel_imo` column. The current master
  parser (tools/gur/parse_masters.py) builds each row from only `name`,
  `dob`, `tin`, `citizenship`, `vessel_name`, `vessel_gur_id` and
  `source_url`. It never sets a `vessel_imo` key, so that v0.1 column is
  left out here as well, for a different reason than dob/tin: the code
  no longer produces it, not that it must be hidden.
- Every other v0.1 column, across all five tables, matches a field the
  current code still produces, field for field. No column is added that
  v0.1 did not already document. Several descriptions are corrected or
  sharpened against what the parser actually does, because the v0.1 text
  sometimes implies more precision (for example, a clean boolean) than
  the parser delivers.
"""
from __future__ import annotations

# --- where each table's data comes from on GUR's site --------------------
# Taken from the parser code's own embedded URLs (tools/gur/scrape.py,
# tools/gur/parse_vessel.py, tools/gur/parse_masters.py), not invented.
SOURCE_PAGES: dict[str, str] = {
    "vessels": (
        "https://war-sanctions.gur.gov.ua/en/transport/ships "
        "(listing, paginated) and https://war-sanctions.gur.gov.ua/en/transport/ships/{gur_id} "
        "(one detail page per vessel, which is where every vessel field is read). "
        "The shadow_fleet flag also depends on "
        "https://war-sanctions.gur.gov.ua/en/transport/shadow-fleet, a second listing "
        "GUR keeps of the same vessels."
    ),
    "ports": (
        "Derived. No GUR page lists ports on its own. Every port comes from the "
        "'Visited ports' block and embedded map data on vessel detail pages, "
        "https://war-sanctions.gur.gov.ua/en/transport/ships/{gur_id}."
    ),
    "visits": (
        "Derived. No GUR page lists visits on its own. Every row comes from the "
        "'Visited ports' block on vessel detail pages, "
        "https://war-sanctions.gur.gov.ua/en/transport/ships/{gur_id}."
    ),
    "companies": (
        "Derived. No GUR page lists companies on its own. Every company comes from "
        "the ship_owner, commercial_manager and safety_manager fields on vessel "
        "detail pages, https://war-sanctions.gur.gov.ua/en/transport/ships/{gur_id}."
    ),
    "masters": "https://war-sanctions.gur.gov.ua/en/transport/captains",
}

# --- one plain sentence per table, for a README's opening line ----------
TABLE_SUMMARY: dict[str, str] = {
    "vessels": (
        "One row per tanker GUR has flagged as part of Russia's "
        "sanctions-evasion shadow fleet."
    ),
    "ports": (
        "One row per port or terminal that at least one shadow-fleet vessel's "
        "GUR page lists among its visited ports."
    ),
    "visits": (
        "One row per vessel-port pair taken from a vessel's 'Visited ports' list "
        "on GUR. GUR gives no date for the call, so a row is an association, "
        "not a dated visit."
    ),
    "companies": (
        "One row per company that GUR names as a ship owner, commercial manager "
        "or safety manager of a shadow-fleet vessel."
    ),
    "masters": (
        "One row per ship master GUR names on its captains listing, linked to "
        "the vessel GUR says that master commands."
    ),
}


_VESSELS = [
    {"name": "imo", "type": "varchar",
     "description": "IMO vessel identification number. From GUR's 'IMO' field."},
    {"name": "gur_id", "type": "varchar",
     "description": ("GUR's internal vessel id. It is the number in the vessel "
                      "detail page URL, .../ships/{gur_id}.")},
    {"name": "name", "type": "varchar",
     "description": "Vessel name. From GUR's 'Vessel name' field."},
    {"name": "updated_date", "type": "varchar",
     "description": ("Date GUR shows under its 'Updated:' label for this vessel "
                      "record. Stored as GUR's own text. Re-check the date "
                      "format against the site before parsing it as a date.")},
    {"name": "flag_current", "type": "varchar",
     "description": "Current flag state. From GUR's 'Flag (Current)' field."},
    {"name": "mmsi", "type": "varchar",
     "description": ("Maritime Mobile Service Identity number. From GUR's "
                      "'MMSI' field.")},
    {"name": "call_sign", "type": "varchar",
     "description": "Vessel radio call sign. From GUR's 'Call sign' field."},
    {"name": "vessel_type", "type": "varchar",
     "description": ("Vessel type, for example crude oil tanker or bunkering "
                      "tanker. From GUR's 'Vessel Type' field.")},
    {"name": "length_m", "type": "double",
     "description": "Vessel length in meters. From GUR's 'Length (m)' field."},
    {"name": "gross_tonnage", "type": "double",
     "description": ("Gross tonnage in tonnes. From GUR's 'Gross tonnage (t)' "
                      "field. 1323 of 1488 vessels carry a value. The range "
                      "is 103 to 164680.")},
    {"name": "dwt", "type": "double",
     "description": ("Deadweight tonnage in tonnes. From GUR's 'DWT (t)' "
                      "field. 1372 of 1488 vessels carry a value. The range "
                      "is 20 to 320472.")},
    {"name": "build_year", "type": "bigint",
     "description": ("Year the vessel was built. From GUR's 'Build year' "
                      "field. GUR gives several years when a vessel was "
                      "rebuilt, as in '2011 / 2015 / 2020'. This column "
                      "holds the first year. One vessel's page shows 2800, "
                      "which is GUR's own error, so that row is null. 1487 "
                      "of 1488 vessels carry a year, from 1965 to 2027.")},
    {"name": "builder", "type": "varchar",
     "description": ("Shipyard that built the vessel. From GUR's "
                      "'Builder (country)' field. GUR's label names a "
                      "country, but the value is the yard's name, as in "
                      "'Koyo Dockyard Co. Ltd'. All 1488 vessels carry a "
                      "value. This collection holds no builder country, "
                      "because GUR publishes none.")},
    {"name": "former_names", "type": "varchar",
     "description": ("Previous vessel names, as a JSON array of strings. "
                      "From GUR's 'Former ship names' field, split on '/'.")},
    {"name": "former_flags", "type": "varchar",
     "description": ("Previous flag states, as a JSON array of strings. "
                      "From GUR's 'Flags (former)' field.")},
    {"name": "category", "type": "varchar",
     "description": ("GUR's risk category label or labels for the vessel, as "
                      "a JSON array of strings. From GUR's 'Category' field.")},
    {"name": "p_and_i_club", "type": "varchar",
     "description": ("The P&I Club, a marine liability insurer, that covers "
                      "the vessel. From GUR's 'P&I Club' field.")},
    {"name": "sanctioned_by", "type": "varchar",
     "description": ("The sanctioning authorities GUR names for this vessel, "
                      "as a JSON array of strings. From the text GUR lists "
                      "under its 'Sanctions' label, up to its 'Sanctions "
                      "lifted' label.")},
    {"name": "sanctions", "type": "varchar",
     "description": ("Derived. The same authorities as `sanctioned_by`, "
                      "repeated as a JSON array of objects, each with one "
                      "key, authority. This catalog builds it by wrapping "
                      "each sanctioned_by entry. It adds no information "
                      "sanctioned_by does not already have.")},
    {"name": "sanctions_lifted", "type": "varchar",
     "description": ("The raw text GUR shows under its 'Sanctions lifted' "
                      "label. Despite the column name, this is not a "
                      "boolean. It holds whatever text GUR publishes there, "
                      "which may be a date, 'Yes', 'No', or blank. Re-check "
                      "the actual value set against the site.")},
    {"name": "ais_shutdown", "type": "boolean",
     "description": ("True only when GUR's 'Cases of AIS shutdown' field "
                      "reads exactly 'Yes'. GUR's own label suggests a count "
                      "of shutdown incidents, not a yes-or-no flag. Re-check "
                      "against the site whether this field ever holds a "
                      "number instead of 'Yes' or 'No', which the current "
                      "parser would read as false.")},
    {"name": "calling_at_russian_ports", "type": "boolean",
     "description": ("True only when GUR's 'Calling at russian ports' field "
                      "reads exactly 'Yes'. Any other text, including blank, "
                      "is read as false.")},
    {"name": "visited_ports", "type": "varchar",
     "description": ("The ports GUR lists under 'Visited ports' for this "
                      "vessel, as a JSON array of objects. Each object has "
                      "port_id, name, country, lat, lng, and is_russian. "
                      "port_id, lat and lng are filled only when this "
                      "catalog could match the port name to a coordinate in "
                      "the page's embedded map data. GUR's list carries no "
                      "date, so this is a list of ports the vessel is "
                      "recorded as having called at, not a dated "
                      "itinerary.")},
    {"name": "visited_port_ids", "type": "varchar",
     "description": ("The port_id values from visited_ports that matched a "
                      "geocoded port on the page, as a JSON array. A visited "
                      "port with no matched coordinate is left out of this "
                      "list even though it still appears in visited_ports.")},
    {"name": "false_data", "type": "varchar",
     "description": ("False identity values GUR says this vessel has "
                      "broadcast, as a JSON array of objects. Each object "
                      "has vessel_name, flag, mmsi and call_sign. From GUR's "
                      "'False data used by the vessel' blocks.")},
    {"name": "ship_owner", "type": "varchar",
     "description": ("The vessel's ship owner, as a JSON object with name, "
                      "company_imo, country and date. From GUR's "
                      "'Ship Owner (IMO / Country / Date)' field.")},
    {"name": "commercial_manager", "type": "varchar",
     "description": ("The vessel's commercial manager, as a JSON object "
                      "with name, company_imo, country and date. From GUR's "
                      "'Commercial ship manager (IMO / Country / Date)' "
                      "field.")},
    {"name": "safety_manager", "type": "varchar",
     "description": ("The vessel's safety management manager, as a JSON "
                      "object with name, company_imo, country and date. "
                      "From GUR's 'Ship Safety Management Manager "
                      "(IMO / Country / Date)' field.")},
    {"name": "description", "type": "varchar",
     "description": ("Free text GUR publishes about the vessel under its "
                      "'Vessel information' heading.")},
    {"name": "web_links", "type": "varchar",
     "description": ("External links found on the vessel's GUR page, as a "
                      "JSON array of URL strings. Links back to "
                      "war-sanctions.gur.gov.ua itself are excluded.")},
    {"name": "photo_url", "type": "varchar",
     "description": ("URL of a vessel photo, when GUR's page embeds one "
                      "under an uploads/Ships/ path. Null when the page has "
                      "no such image.")},
    {"name": "source_url", "type": "varchar",
     "description": ("URL of this vessel's GUR detail page, "
                      "https://war-sanctions.gur.gov.ua/en/transport/ships/"
                      "{gur_id}.")},
    {"name": "scrape_date", "type": "varchar",
     "description": ("Date this catalog scraped the GUR page, in ISO 8601. "
                      "This is the catalog's own record of when it fetched "
                      "the page, not a date GUR publishes.")},
    {"name": "sanctioned_eu", "type": "boolean",
     "description": ("Derived. True when sanctioned_by contains an entry "
                      "matching 'EU', as a whole word or an exact match, "
                      "case-insensitive. Computed by this catalog. GUR does "
                      "not publish a separate EU flag.")},
    {"name": "sanctioned_us", "type": "boolean",
     "description": ("Derived. True when sanctioned_by contains an entry "
                      "matching 'USA', as a whole word or an exact match, "
                      "case-insensitive. Computed by this catalog. GUR does "
                      "not publish a separate US flag.")},
    {"name": "sanctioned_uk", "type": "boolean",
     "description": ("Derived. True when sanctioned_by contains an entry "
                      "matching 'UK', as a whole word or an exact match, "
                      "case-insensitive. Computed by this catalog. GUR does "
                      "not publish a separate UK flag.")},
    {"name": "sanctioned_ua", "type": "boolean",
     "description": ("Derived. True when sanctioned_by contains an entry "
                      "matching 'Ukraine', as a whole word or an exact "
                      "match, case-insensitive. Computed by this catalog. "
                      "GUR does not publish a separate Ukraine flag.")},
    {"name": "sanctioned_ch", "type": "boolean",
     "description": ("Derived. True when sanctioned_by contains an entry "
                      "matching 'Switzerland', as a whole word or an exact "
                      "match, case-insensitive. Computed by this catalog. "
                      "GUR does not publish a separate Switzerland flag.")},
    {"name": "sanctioned_ca", "type": "boolean",
     "description": ("Derived. True when sanctioned_by contains an entry "
                      "matching 'Canada', as a whole word or an exact match, "
                      "case-insensitive. Computed by this catalog. GUR does "
                      "not publish a separate Canada flag.")},
    {"name": "shadow_fleet", "type": "boolean",
     "description": ("Derived. True when this vessel's gur_id also appears "
                      "in GUR's separate shadow-fleet listing section, at "
                      "https://war-sanctions.gur.gov.ua/en/transport/"
                      "shadow-fleet. This catalog computes the flag by "
                      "walking that listing and the full ships listing and "
                      "comparing the ids. GUR does not publish this as a "
                      "labeled field on the vessel's own detail page.")},
    {"name": "geometry", "type": "geometry",
     "description": ("Derived. GUR publishes no coordinate for a vessel "
                      "itself. This catalog builds a MultiPoint from the "
                      "coordinates in visited_ports. A vessel with no "
                      "geocoded visited port gets a null geometry instead "
                      "of being dropped.")},
]

_PORTS = [
    {"name": "port_id", "type": "bigint",
     "description": ("Derived. The port's id from GUR's embedded map data "
                      "on a vessel's detail page. This catalog groups every "
                      "vessel's visited-ports entries by this id to build "
                      "one row per port.")},
    {"name": "name", "type": "varchar",
     "description": ("Derived. Port name, from GUR's 'Visited ports' list "
                      "on a vessel detail page, matched to this port's id "
                      "in the page's map data.")},
    {"name": "country", "type": "varchar",
     "description": ("Derived. The country GUR lists for this port in a "
                      "vessel's 'Visited ports' entry, for example "
                      "'Russia'.")},
    {"name": "is_russian", "type": "boolean",
     "description": "Derived. True when country reads 'russia', case-insensitive."},
    {"name": "lat", "type": "double",
     "description": ("Derived. Latitude in WGS84, from the embedded map "
                      "data on a vessel's GUR page that named this port.")},
    {"name": "lng", "type": "double",
     "description": "Derived. Longitude in WGS84, from the same map data as lat."},
    {"name": "vessel_count", "type": "bigint",
     "description": "Derived. Count of the distinct vessel IMO numbers in vessel_imos."},
    {"name": "vessel_imos", "type": "varchar",
     "description": ("Derived. IMO numbers of every vessel whose GUR page "
                      "lists this port among its 'Visited ports', as a JSON "
                      "array of strings.")},
    {"name": "geometry", "type": "geometry",
     "description": ("Derived. Point in WGS84 at this port's lat and lng. "
                      "This catalog builds it from the vessel page's "
                      "embedded map data. Null when no vessel page geocoded "
                      "this port.")},
]

_VISITS = [
    {"name": "imo", "type": "varchar",
     "description": ("Derived. The vessel's IMO number, copied from the "
                      "vessel row this row comes from. Each row pairs one "
                      "vessel with one port from that vessel's 'Visited "
                      "ports' list on GUR. GUR's list carries no date, so "
                      "this is a vessel-port association, not a dated "
                      "visit. This table has no date column anywhere.")},
    {"name": "vessel_gur_id", "type": "varchar",
     "description": "Derived. The vessel's GUR id, copied from the vessel row."},
    {"name": "vessel_name", "type": "varchar",
     "description": "Derived. The vessel's name, copied from the vessel row."},
    {"name": "port_id", "type": "bigint",
     "description": ("Derived. The port's id, matched from GUR's embedded "
                      "map data. As with the whole table, this row records "
                      "that the vessel is listed as having called at this "
                      "port. GUR gives no date for the call. Verified by "
                      "reading tools/gur/derive.py's build_visits function, "
                      "which has no date field, and the port-parsing code "
                      "in tools/gur/parse_vessel.py, which reads no date "
                      "out of GUR's 'Visited ports' text.")},
    {"name": "port_name", "type": "varchar",
     "description": ("Derived. The port's name. Like port_id, this is an "
                      "undated association. GUR does not say when the "
                      "vessel called here, only that it is recorded as "
                      "having done so.")},
    {"name": "port_country", "type": "varchar",
     "description": "Derived. The country GUR lists for this port."},
    {"name": "is_russian", "type": "boolean",
     "description": ("Derived. True when port_country reads 'russia', "
                      "case-insensitive.")},
    {"name": "lat", "type": "double",
     "description": "Derived. Latitude in WGS84 of the port, from GUR's embedded map data."},
    {"name": "lng", "type": "double",
     "description": "Derived. Longitude in WGS84 of the port."},
    {"name": "geometry", "type": "geometry",
     "description": ("Derived. Point in WGS84 at this visit's port "
                      "location. Null when the port has no geocoded "
                      "coordinate.")},
]

_COMPANIES = [
    {"name": "company_imo", "type": "varchar",
     "description": ("Derived. The company's IMO id, from the company_imo "
                      "field inside a vessel's ship_owner, "
                      "commercial_manager or safety_manager block on its "
                      "GUR page. This catalog groups every vessel's company "
                      "references by this id to build one row per "
                      "company.")},
    {"name": "name", "type": "varchar",
     "description": ("Derived. Company name, from the same company block "
                      "on a vessel's GUR page.")},
    {"name": "country", "type": "varchar",
     "description": "Derived. The country GUR lists for the company in that block."},
    {"name": "roles", "type": "varchar",
     "description": ("Derived. The roles this company plays across the "
                      "fleet, as a JSON array of strings drawn from "
                      "'owner', 'commercial_manager' and 'safety_manager'. "
                      "A company can hold more than one role.")},
    {"name": "vessel_count", "type": "bigint",
     "description": "Derived. Count of the distinct vessel IMO numbers in vessel_imos."},
    {"name": "vessel_imos", "type": "varchar",
     "description": ("Derived. IMO numbers of every vessel linked to this "
                      "company in any role, as a JSON array of strings.")},
]

_MASTERS = [
    {"name": "name", "type": "varchar",
     "description": ("Ship master's full name, from the 'Name' field on "
                      "the master's card on GUR's captains listing.")},
    {"name": "citizenship", "type": "varchar",
     "description": ("Citizenship GUR lists for the master, from the "
                      "'Citizenship' field on the same card.")},
    {"name": "vessel_name", "type": "varchar",
     "description": ("Name of the vessel GUR says this master commands, "
                      "from the 'Master of the vessel' field on the same "
                      "card.")},
    {"name": "vessel_gur_id", "type": "varchar",
     "description": ("GUR id of the vessel this master commands, matched "
                      "from a /transport/ships/{id} link near this "
                      "master's card on the captains listing. Joins to "
                      "vessels.gur_id.")},
    {"name": "source_url", "type": "varchar",
     "description": ("URL of the GUR captains listing page this master's "
                      "card came from, "
                      "https://war-sanctions.gur.gov.ua/en/transport/"
                      "captains. Every master row shares this one URL. GUR "
                      "gives masters no individual detail page.")},
]

# `dob` and `tin` are deliberately absent above. v0.1 documented both, but
# AGENTS.md "Personal data and safety" and docs/HANDOFF.md decision 2
# require this catalog to drop them, and gur_common.MASTER_DROP does the
# dropping before a master row reaches staging. `vessel_imo`, also in the
# v0.1 masters columns, is absent for a different reason: the current
# tools/gur/parse_masters.py never sets that key, so the code does not
# produce it.

COLUMNS: dict[str, list[dict]] = {
    "vessels": _VESSELS,
    "ports": _PORTS,
    "visits": _VISITS,
    "companies": _COMPANIES,
    "masters": _MASTERS,
}
