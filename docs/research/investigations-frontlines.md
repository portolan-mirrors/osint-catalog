# Research: OSINT investigations and frontlines

Research date: 2026-12-11, by web research agents. Tags: **[A]**,
**[R]**, **UNVERIFIED**.

These producers publish official exports but state no license. The
maintainer decided on 2026-12-11 to mirror those exports as
`rights-reserved`, with attribution and a takedown notice. Producers whose
terms forbid redistribution get `link-only`. Send the drafts in
[../outreach.md](../outreach.md) either way.

## Bellingcat: Ukraine civilian harm TimeMap (rights-reserved, tier 1)

- Code: https://github.com/bellingcat/ukraine-timemap. Its README says the
  complete data can be downloaded from
  https://bellingcat-embeds.ams3.cdn.digitaloceanspaces.com/production/ukr/timemap/api.json
  **[A]**.
- The research agent's fetch of `api.json` failed, so the schema and size
  are unchecked. The TimeMap format is events with dates, locations and
  categories, linked to sources and associations **[R]**.
- More than 2,500 verified incidents, February 2022 onward. The map may be
  archived and no longer updated **UNVERIFIED**.
- License: the repo has a LICENSE.md for the code, which was not read. No
  data license was found.
- Other Bellingcat GitHub repositories are mostly tools (osint, auto-
  archiver, and others), not datasets. No other open geodata release was
  found.

## CIR Sudan Witness Data Hub (rights-reserved, tier 2)

- https://sudanwitness.info-res.org/datasets. Offers CSV, KML, Zip,
  GeoJSON, GeoTIFF and PNG downloads, plus GeoServices, WMS and WFS
  endpoints **[R]**. No terms text was found.
- Points: airstrikes, fires and other incidents, from April 2023.
- Prefer the WFS. Record the endpoint and layer names in the registry.
- CIR's Eyes on Russia map (about 32,000 pins **[R]**) has no download.
  Not planned.

## GeoConfirmed (rights-reserved, tier 2)

- KML exports per theater:
  `https://cdn.geoconfirmed.org/geoconfirmed/kmls/ukraine-google-earth.kml`
  and `https://geoconfirmed.org/api/map/ExportAsKml/Ukraine` **[R]**.
  There is also a QGIS plugin.
- Terms: the ToS page returned 403. The robots.txt has a Cloudflare
  Content-Signal `search=yes, ai-train=no, use=reference` **[A]**.
- Read the ToS by hand before building, and check the content signal
  with the maintainer. Theaters include Ukraine, Syria, the Sahel and
  others.

## ICIJ Offshore Leaks (share-alike, tier 3)

- https://offshoreleaks-data.icij.org/offshoreleaks/csv/full-oldb.LATEST.zip.
  The database is under the Open Database License and its contents under
  CC BY-SA. "Always cite the International Consortium of Investigative
  Journalists" **[A]** (https://offshoreleaks.icij.org/pages/database).
- More than 810,000 entities from the Offshore Leaks, Panama, Bahamas,
  Paradise and Pandora Papers. Addresses are free text. Geocoding is an
  open decision (HANDOFF 1).

## Frontlines: link-only

| Source | Terms (quoted) | Notes |
|---|---|---|
| DeepStateMap (https://deepstatemap.live) | License page https://deepstatemap.live/license-en.html: "Unauthorized distribution, publication, proxying, or other methods of transferring the API to third parties are prohibited." Commercial use requires prior approval **[A]** | `https://deepstatemap.live/api/history/last` returned GeoJSON (HTTP 200) **[A]**. The third-party mirror cyterat/deepstate-map-data (GPL-3.0) does not override the upstream terms |
| ISW / CTP Ukraine control of terrain | Item license: "This geodata is the exclusive intellectual property of the Institute for the Study of War (ISW). You may not use this geodata without the written consent of ISW." **[A]** (ArcGIS item 9f04944a2fe84edab9da31750c2b15eb) | Layers on services5.arcgis.com, org `SaBe5HMtmnbqSWlu`, owner `gbarros_understandingwar`. Includes `VIEW_RussiaCoTinUkraine_V3`, `AssessedRussianAdvanceInUkraine_V2_view`, `ClaimedRussianTerritoryinUkraine_V2_view` and `RUAF_Field_Fortifications_Polylines` |

A link-only collection's README names the open alternative. There is no
open frontline dataset. Say so, and link the nearest open proxies: the
FIRMS conflict fires and UCDP events.

## Rejected

| Source | Reason |
|---|---|
| Liveuamap | commercial, restrictive terms (**UNVERIFIED**) |
| Conflict Ecology damage portal (Scher & Van Den Hoek) | "open-access" but gated; license unknown. Email data@conflict-ecology.org (outreach) |
| ASPI Xinjiang Data Project facilities | no license found (outreach) |
| Forensic Architecture gaza-public-data | no license, which means all rights reserved |
| OCCRP Aleph | access by application |
| Airwars | data by request |
| Texty datasets | no license; little geodata |
