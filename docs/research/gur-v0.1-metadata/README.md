# GUR Shadow Fleet Catalog

A cloud-native catalog of Russia's maritime sanctions-evasion (“shadow”) fleet, built from Ukraine's Defence Intelligence (GUR) War & Sanctions portal.

- 🌍 **Live data:** <https://data.source.coop/cholmes/gur-shadow-fleet/>
- 🧭 **Browse the catalog:** [Portolan browser](https://browser.portolan-sdi.org/#/external/data.source.coop/cholmes/gur-shadow-fleet/catalog.json)
- 🤖 **For AI agents:** [`llms.txt`](https://data.source.coop/cholmes/gur-shadow-fleet/llms.txt)
- ⚖️ **Rights & provenance:** [`RIGHTS.md`](https://data.source.coop/cholmes/gur-shadow-fleet/RIGHTS.md)
- 🔗 **Original source:** [GUR War & Sanctions](https://war-sanctions.gur.gov.ua/en/transport/shadow-fleet)

## Background

Ukraine's Defence Intelligence (GUR) publishes the [War & Sanctions portal](https://war-sanctions.gur.gov.ua) to document the networks Russia uses to evade international sanctions. The **shadow fleet** (also “dark” or “ghost” fleet) is the armada of mostly ageing tankers used to move sanctioned Russian and Iranian oil outside Western oversight and the G7 oil price cap. GUR counts roughly **1,400 vessels — about 17% of the world's oil-tanker fleet, over 100 million DWT combined**.

These ships share a recognisable pattern: flags of convenience, opaque single-vessel shell owners in jurisdictions like Hong Kong and the Seychelles, frequent name and flag changes, missing or dubious P&I insurance, and **AIS transponders switched off** to hide calls at Russian terminals. GUR links the fleet to **more than 50 incidents from the Danish Straits to Malaysia** since 2022, and warns of the environmental risk these poorly-maintained vessels pose in crowded sea lanes.

This catalog captures that portal as five linked, cloud-native tables — **1,404 vessels**, **1,244 ports**, **19,678 port calls**, plus their companies and masters — as GeoParquet (with PMTiles for the mappable ones) and plain Parquet, described with STAC metadata so they can be queried in place with DuckDB or browsed online without a download.

## Collections

| Collection | Rows | Geometry | What it is |
|---|---:|---|---|
| [🚢 vessels](#vessels) | 1,404 | MultiPoint | The core registry: one row per shadow-fleet tanker. |
| [⚓ ports](#ports) | 1,244 | Point | Ports and terminals visited by shadow-fleet vessels. |
| [🧭 visits](#visits) | 19,678 | Point | The vessel↔port edge list: one row per recorded port call. |
| [🏢 companies](#companies) | 1,518 | — | Ownership & management companies tied to the fleet. |
| [👤 masters](#masters) | 534 | — | Ship masters (captains) named in connection with the fleet. |


### vessels

🚢 **1,404 rows** · Geometry: MultiPoint — the ports each vessel is recorded as having visited

The core registry — one row per tanker GUR has flagged as part of the shadow fleet (~1,400 vessels). Each record carries vessel identity (IMO, MMSI, call sign, current and former names and flags), technical specs (type, length, gross tonnage, deadweight, build year and shipyard), the sanctions imposed and by whom, operational red flags (AIS shutdowns, calls at Russian ports, false identification data), and nested owner / commercial-manager / safety-manager company details. The geometry is a MultiPoint of the ports the vessel has visited.

Per-jurisdiction booleans (`sanctioned_eu`, `sanctioned_us`, `sanctioned_uk`, `sanctioned_ua`, `sanctioned_ch`, `sanctioned_ca`) make it easy to filter by who has designated a vessel, while `sanctioned_by` keeps the raw authority list. The `ship_owner`, `commercial_manager` and `safety_manager` columns are JSON objects holding a company name, IMO and country — pull fields with `json_extract_string(...)` and match their `company_imo` against the **companies** table. `visited_port_ids` links to **ports** / **visits**, and `gur_id` links to **masters**.

[folder](https://data.source.coop/cholmes/gur-shadow-fleet/vessels/) · [GeoParquet](https://data.source.coop/cholmes/gur-shadow-fleet/vessels/vessels.parquet) · [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/cholmes/gur-shadow-fleet/vessels/collection.json) · [llms.txt](https://data.source.coop/cholmes/gur-shadow-fleet/vessels/llms.txt) · [collection.json](https://data.source.coop/cholmes/gur-shadow-fleet/vessels/collection.json)

<details><summary>Schema</summary>

| Column | Type | Description |
|---|---|---|
| `imo` | varchar | IMO vessel identifier number |
| `gur_id` | varchar | GUR internal vessel ID |
| `name` | varchar | Vessel name as listed in GUR |
| `updated_date` | varchar | Date GUR last updated the vessel record |
| `flag_current` | varchar | Current flag state |
| `mmsi` | varchar | Maritime Mobile Service Identity number |
| `call_sign` | varchar | Vessel radio call sign |
| `vessel_type` | varchar | Type of vessel (e.g. crude oil tanker, bunkering tanker) |
| `length_m` | double | Vessel length in metres |
| `gross_tonnage` | double | Gross tonnage |
| `dwt` | double | Deadweight tonnage |
| `build_year` | bigint | Year the vessel was built |
| `builder` | varchar | Shipyard that built the vessel |
| `builder_country` | integer | Country where the vessel was built |
| `former_names` | varchar | Previous vessel names (JSON array) |
| `former_flags` | varchar | Previous flag states (JSON array) |
| `category` | varchar | GUR risk category (JSON) |
| `p_and_i_club` | varchar | P&I Club providing liability insurance |
| `sanctioned_by` | varchar | List of sanctioning authorities (JSON array) |
| `sanctions` | varchar | Raw sanctions text from GUR (JSON) |
| `sanctions_lifted` | varchar | Whether sanctions have been lifted |
| `ais_shutdown` | boolean | Whether the AIS transponder has been shut off |
| `calling_at_russian_ports` | boolean | Whether the vessel calls at Russian ports |
| `visited_ports` | varchar | Ports visited, with coordinates (JSON array) |
| `visited_port_ids` | varchar | Port IDs visited (JSON array) |
| `false_data` | varchar | False identification data used by the vessel (JSON) |
| `ship_owner` | varchar | Ship owner: name, company IMO, country, date (JSON object) |
| `commercial_manager` | varchar | Commercial manager: name, company IMO, country, date (JSON object) |
| `safety_manager` | varchar | Safety manager: name, company IMO, country, date (JSON object) |
| `description` | varchar | Vessel description from GUR |
| `web_links` | varchar | External web links from the GUR page (JSON array) |
| `photo_url` | varchar | URL to a vessel photo |
| `source_url` | varchar | URL of the GUR source page for this record |
| `scrape_date` | varchar | Date the GUR page was scraped (ISO 8601) |
| `sanctioned_eu` | boolean | Sanctioned by the EU |
| `sanctioned_us` | boolean | Sanctioned by the USA |
| `sanctioned_uk` | boolean | Sanctioned by the UK |
| `sanctioned_ua` | boolean | Sanctioned by Ukraine |
| `sanctioned_ch` | boolean | Sanctioned by Switzerland |
| `sanctioned_ca` | boolean | Sanctioned by Canada |
| `shadow_fleet` | boolean | Whether the vessel is in the shadow fleet |
| `geometry` | geometry | Point/MultiPoint geometry (WGS84) |

</details>

```sql
-- Largest EU-sanctioned tankers
SELECT name, imo, flag_current, vessel_type, dwt
FROM read_parquet('https://data.source.coop/cholmes/gur-shadow-fleet/vessels/vessels.parquet')
WHERE sanctioned_eu
ORDER BY dwt DESC
LIMIT 10;
```

### ports

⚓ **1,244 rows** · Geometry: Point — the port location · PMTiles tileset

One row per port or terminal that at least one shadow-fleet vessel is recorded as having called at (~1,240 locations), geocoded to a point from GUR's embedded map. Each port carries its country, a flag for whether it lies in Russia (`is_russian`), and the count and IMO list of the vessels that visited. Also published as a PMTiles tileset for web mapping.

Use `vessel_count` to find the busiest hubs, or `is_russian` to isolate loading terminals inside Russia. Join `port_id` to the **visits** and **vessels** tables to expand the vessel lists.

[folder](https://data.source.coop/cholmes/gur-shadow-fleet/ports/) · [GeoParquet](https://data.source.coop/cholmes/gur-shadow-fleet/ports/ports.parquet) · [PMTiles](https://data.source.coop/cholmes/gur-shadow-fleet/ports/ports.pmtiles) · [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/cholmes/gur-shadow-fleet/ports/collection.json) · [llms.txt](https://data.source.coop/cholmes/gur-shadow-fleet/ports/llms.txt) · [collection.json](https://data.source.coop/cholmes/gur-shadow-fleet/ports/collection.json)

<details><summary>Schema</summary>

| Column | Type | Description |
|---|---|---|
| `port_id` | bigint | Unique port identifier |
| `name` | varchar | Port name |
| `country` | varchar | Country where the port / company is located |
| `is_russian` | boolean | Whether the port is in Russia |
| `lat` | double | Latitude (WGS84) |
| `lng` | double | Longitude (WGS84) |
| `vessel_count` | bigint | Number of distinct vessels linked to this row |
| `vessel_imos` | varchar | IMO numbers of the linked vessels (JSON array) |
| `geometry` | geometry | Point/MultiPoint geometry (WGS84) |

</details>

```sql
-- Busiest ports outside Russia
SELECT name, country, vessel_count
FROM read_parquet('https://data.source.coop/cholmes/gur-shadow-fleet/ports/ports.parquet')
WHERE NOT is_russian
ORDER BY vessel_count DESC
LIMIT 10;
```

### visits

🧭 **19,678 rows** · Geometry: Point — the visited port location · PMTiles tileset

The many-to-many link between vessels and ports — one row per recorded port call (~19,700 edges). Each row carries the vessel (IMO, GUR id, name), the port (id, name, country, Russian flag) and the port's point geometry, so it maps directly. Join to **vessels** on `imo` and to **ports** on `port_id`. Also published as PMTiles.

This is the table to query for movement patterns: which vessels touched a given port, how many calls a vessel made, or the share of calls landing at Russian terminals (`is_russian`).

[folder](https://data.source.coop/cholmes/gur-shadow-fleet/visits/) · [GeoParquet](https://data.source.coop/cholmes/gur-shadow-fleet/visits/visits.parquet) · [PMTiles](https://data.source.coop/cholmes/gur-shadow-fleet/visits/visits.pmtiles) · [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/cholmes/gur-shadow-fleet/visits/collection.json) · [llms.txt](https://data.source.coop/cholmes/gur-shadow-fleet/visits/llms.txt) · [collection.json](https://data.source.coop/cholmes/gur-shadow-fleet/visits/collection.json)

<details><summary>Schema</summary>

| Column | Type | Description |
|---|---|---|
| `imo` | varchar | IMO vessel identifier number |
| `vessel_gur_id` | varchar | GUR ID of the vessel |
| `vessel_name` | varchar | Name of the vessel |
| `port_id` | bigint | Unique port identifier |
| `port_name` | varchar | Name of the port visited |
| `port_country` | varchar | Country of the port visited |
| `is_russian` | boolean | Whether the port is in Russia |
| `lat` | double | Latitude (WGS84) |
| `lng` | double | Longitude (WGS84) |
| `geometry` | geometry | Point/MultiPoint geometry (WGS84) |

</details>

```sql
-- Every port call by one vessel (by IMO string)
SELECT vessel_name, port_name, port_country, is_russian
FROM read_parquet('https://data.source.coop/cholmes/gur-shadow-fleet/visits/visits.parquet')
WHERE imo = '9261657';
```

### companies

🏢 **1,518 rows** · non-spatial

One row per company (~1,500) that appears as a ship owner, commercial manager or safety manager of a shadow-fleet vessel — typically the single-vessel shell structures in jurisdictions like Hong Kong and the Seychelles that obscure beneficial ownership. Carries the company IMO id, name, country, the role(s) it plays and the vessels it is tied to. Non-spatial plain Parquet.

Join `company_imo` back to the nested `ship_owner` / `commercial_manager` / `safety_manager` structs in **vessels**. `roles` is a JSON array because a company can play more than one role across the fleet.

[folder](https://data.source.coop/cholmes/gur-shadow-fleet/companies/) · [Parquet](https://data.source.coop/cholmes/gur-shadow-fleet/companies/companies.parquet) · [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/cholmes/gur-shadow-fleet/companies/collection.json) · [llms.txt](https://data.source.coop/cholmes/gur-shadow-fleet/companies/llms.txt) · [collection.json](https://data.source.coop/cholmes/gur-shadow-fleet/companies/collection.json)

<details><summary>Schema</summary>

| Column | Type | Description |
|---|---|---|
| `company_imo` | varchar | IMO company identifier |
| `name` | varchar | Company name |
| `country` | varchar | Country where the port / company is located |
| `roles` | varchar | Company roles: owner, manager, etc. (JSON array) |
| `vessel_count` | bigint | Number of vessels this company is linked to |
| `vessel_imos` | varchar | IMO numbers of the linked vessels (JSON array) |

</details>

```sql
-- Companies tied to the most vessels
SELECT name, country, roles, vessel_count
FROM read_parquet('https://data.source.coop/cholmes/gur-shadow-fleet/companies/companies.parquet')
ORDER BY vessel_count DESC
LIMIT 10;
```

### masters

👤 **534 rows** · non-spatial

One row per ship master (captain) GUR names in connection with a shadow-fleet vessel (534 individuals), with name, date of birth, tax id (TIN), citizenship and the vessel they command (name, GUR id, IMO). This is personal data published by GUR — handle it accordingly. Non-spatial plain Parquet; join to **vessels** on `vessel_imo` / `vessel_gur_id`.

Grouping by `citizenship` shows which nationalities crew the fleet; joining to **vessels** attaches each master to the tanker's sanctions and ownership context.

[folder](https://data.source.coop/cholmes/gur-shadow-fleet/masters/) · [Parquet](https://data.source.coop/cholmes/gur-shadow-fleet/masters/masters.parquet) · [browse](https://browser.portolan-sdi.org/#/external/data.source.coop/cholmes/gur-shadow-fleet/masters/collection.json) · [llms.txt](https://data.source.coop/cholmes/gur-shadow-fleet/masters/llms.txt) · [collection.json](https://data.source.coop/cholmes/gur-shadow-fleet/masters/collection.json)

<details><summary>Schema</summary>

| Column | Type | Description |
|---|---|---|
| `name` | varchar | Ship master's full name |
| `dob` | varchar | Date of birth of the ship master |
| `tin` | varchar | Tax identification number |
| `citizenship` | varchar | Citizenship of the ship master |
| `vessel_name` | varchar | Name of the vessel |
| `vessel_gur_id` | varchar | GUR ID of the vessel |
| `source_url` | varchar | URL of the GUR source page for this master |
| `vessel_imo` | varchar | IMO number of the vessel the master commands |

</details>

```sql
-- Masters grouped by citizenship
SELECT citizenship, count(*) AS masters
FROM read_parquet('https://data.source.coop/cholmes/gur-shadow-fleet/masters/masters.parquet')
GROUP BY citizenship
ORDER BY masters DESC;
```

## Accessing the data

Every table is a single Parquet file you can query directly over HTTP with [DuckDB](https://duckdb.org) — no download step. The spatial tables (`vessels`, `ports`, `visits`) are GeoParquet; `ports` and `visits` also ship as [PMTiles](https://docs.protomaps.com/pmtiles/) for web maps.

```sql
INSTALL spatial; LOAD spatial;

-- Vessels sanctioned by both the EU and the US, with their owner company
SELECT v.name, v.imo, v.flag_current, v.dwt,
       json_extract_string(v.ship_owner, '$.name') AS owner
FROM read_parquet('https://data.source.coop/cholmes/gur-shadow-fleet/vessels/vessels.parquet') v
WHERE v.sanctioned_eu AND v.sanctioned_us
ORDER BY v.dwt DESC;

-- Busiest Russian ports by number of shadow-fleet calls
SELECT port_name, count(*) AS calls
FROM read_parquet('https://data.source.coop/cholmes/gur-shadow-fleet/visits/visits.parquet')
WHERE is_russian
GROUP BY port_name ORDER BY calls DESC LIMIT 10;
```

See the per-collection [`llms.txt`](#collections) files for join keys and more examples, or open the [Portolan browser](https://browser.portolan-sdi.org/#/external/data.source.coop/cholmes/gur-shadow-fleet/catalog.json) to explore interactively.

## Rights & provenance

Source data © Defence Intelligence of Ukraine (GUR), War & Sanctions portal (https://war-sanctions.gur.gov.ua). Redistributed here for sanctions-transparency and research purposes. No open license is asserted by the source; **all rights remain with GUR**. Attribution required. Permission/licensing outreach is in progress. Coordinates are GUR-provided and not independently verified. The masters table contains personal data — use it responsibly and lawfully.
