# Research: OSINT investigations and frontlines

Research date: 2026-12-11, by web research agents. Tags: **[A]**,
**[R]**, **UNVERIFIED**.

Verification pass, 2026-12-11: every claim below was checked again by
fetching the live endpoints and terms pages. Findings are recorded in
`tools/sources.d/investigations.json` and `tools/sources.d/frontlines.json`
as `verified`, `terms_quote`, `attribution`, `takedown_contact` and
updated `notes` fields on each entry. The sections below carry the same
facts in prose.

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
- Verified 2026-12-11: `api.json` resolves HTTP 200 (served as
  `binary/octet-stream`, 1,126,003 bytes). It is a flat JSON array of
  2,517 records dated 2022-02-24 to 2025-07-09, each with fields `id`,
  `date`, `description`, `location`, `latitude`, `longitude`, `impact`,
  `weapon_system`, `sources`, `graphic`. No field names a victim
  directly, but `description` is free text and may name individuals
  (reporters, officials, residents); it should be reviewed before use,
  per AGENTS.md's rule against columns that identify victims.
- More than 2,500 verified incidents, February 2022 onward. Confirmed:
  the GitHub repo `bellingcat/ukraine-timemap` is **not** archived
  (`archived: false`) and was last pushed 2026-10-13
  (https://api.github.com/repos/bellingcat/ukraine-timemap), so it is
  still maintained as of this check. Whether `api.json` itself is
  refreshed on a schedule was not checked.
- License: the repo has a LICENSE.md for the code, which was not read.
  No data license was found anywhere on bellingcat.com,
  ukraine.bellingcat.com, or in the repo. GitHub's own license metadata
  for the repo reports `key: other`, `spdx_id: NOASSERTION` — code only,
  not data. No producer-specified attribution wording was found. A
  general contact page exists at https://www.bellingcat.com/contact/
  (HTTP 200) for a takedown request; no dataset-specific contact was
  found.
- Other Bellingcat GitHub repositories are mostly tools (osint, auto-
  archiver, and others), not datasets. No other open geodata release was
  found.

## CIR Sudan Witness Data Hub (rights-reserved, tier 2)

- https://sudanwitness.info-res.org/datasets. Offers CSV, KML, Zip,
  GeoJSON, GeoTIFF and PNG downloads, plus GeoServices, WMS and WFS
  endpoints **[R]**.
- Verified 2026-12-11, via the site's ArcGIS Hub DCAT feed
  (https://sudanwitness.info-res.org/api/feed/dcat-us/1.1.json): the
  incident layer is `SUW_Incidents` (2,162 point features) and the fire
  layer is `Fires_Sudan` (1,351 point features), both served from
  `https://services-eu1.arcgis.com/06WOSMGHsCnaFyMp/arcgis/rest/services/`.
  The WFS endpoint
  (`.../SUW_Incidents/FeatureServer/WFSServer?service=wfs&request=getcapabilities`)
  resolves HTTP 200. The DCAT feed's `license` field is empty for both
  layers, and the FeatureServer metadata's `copyrightText` is also empty
  for both — no license or terms text exists for the incidents or fires
  data. (A separate boundary layer in the same feed, `Sudan_States`,
  does carry a COD/FOD Terms of Use note; that is specific to that
  boundary dataset, not the incidents or fires layers.)
- The producer's main site, info-res.org, returned HTTP 403 to every
  automated fetch attempt (curl and the WebFetch tool), so a general CIR
  Terms of Use page, or a takedown contact, could not be checked by this
  agent. State plainly: **could not verify**, site blocks automated
  clients.
- `SUW_Incidents` fields: `A_CIR_Status`, `B_Grapic_Content_level`,
  `Link`, `B_Data_Type`, `C_Brief_Description`, `D_Location_status`,
  `D_Country`, `D_States`, `D_City`, `E_Forms_of_violence`,
  `E_Harm_to_Persons`,
  `E_Activities_of_military_police_and_armed_groups`,
  `E_Location_Or_Nature`, `E_Visible_Verified_Perpetrators`,
  `E_Airstrikes`, `Entry_Number`, `D_Latitude`, `D_Longitude`,
  `D_Verified_Date`, `OBJECTID1`, `Map_category`. No field names an
  individual directly, but `C_Brief_Description` is free text and should
  be checked for named individuals before use, per AGENTS.md.
- Points: airstrikes, fires and other incidents, from April 2023.
  **Correction (build, 2026-12-11):** this undercounts the actual coverage.
  Built `cir-sudan-witness` from the full `SUW_Incidents` layer (2,162
  rows) spans `D_Verified_Date` 2020-12-01 to 2026-10-28, not from April
  2023. Verified directly against the FeatureServer's own min/max
  statistics query at build time. Almost all rows are in Sudan; a handful
  (14 of 2,162) fall just across a neighbouring border (Chad, Ethiopia,
  Central African Republic, Egypt, Kenya, Rwanda, Saudi Arabia).
- Prefer the WFS or FeatureServer; both confirmed live. Record the
  endpoint and layer names in the registry (done).
- CIR's Eyes on Russia map (about 32,000 pins **[R]**) has no download.
  Not planned.

## GeoConfirmed (rights-reserved, tier 2)

- KML exports per theater:
  `https://cdn.geoconfirmed.org/geoconfirmed/kmls/ukraine-google-earth.kml`
  and `https://geoconfirmed.org/api/map/ExportAsKml/Ukraine` **[R]**.
  There is also a QGIS plugin.
- **CRITICAL, verified 2026-12-11: both of these endpoints are now
  dead.** `cdn.geoconfirmed.org` fails DNS resolution ("Could not
  resolve host"). `https://geoconfirmed.org/api/map/ExportAsKml/Ukraine`
  returns HTTP 404. No working bulk-export endpoint for GeoConfirmed
  could be found by automated means. `geoconfirmed.org/robots.txt`
  disallows `/api/` for crawlers except `/api/tiles/` (a vector-tile
  path, not a bulk export): `Disallow: /api/` then `Allow: /api/tiles/`.
- Terms: the ToS page returned 403 to the research agent. On this pass,
  no ToS, Privacy, or Legal page could be found anywhere on the public
  site: `/terms`, `/tos`, `/privacy`, `/legal`, `/about`,
  `/terms-of-service` and `/terms-of-use` all return HTTP 404, and none
  of these appear in `sitemap.xml`. The robots.txt Cloudflare
  Content-Signal is confirmed: `search=yes, ai-train=no, use=reference`
  **[A]**. No statement forbidding redistribution was found, but no
  statement permitting it was found either, and no contact or takedown
  route was found.
- **Do not build this collection until a maintainer finds a current,
  working export endpoint by hand**, and checks for any terms presented
  only inside the app UI (a static-page crawl cannot reach those).
  Theaters include Ukraine, Syria, the Sahel and others.

## ICIJ Offshore Leaks (share-alike, tier 3)

- https://offshoreleaks-data.icij.org/offshoreleaks/csv/full-oldb.LATEST.zip.
  The database is under the Open Database License and its contents under
  CC BY-SA. "Always cite the International Consortium of Investigative
  Journalists" **[A]** (https://offshoreleaks.icij.org/pages/database).
- More than 810,000 entities from the Offshore Leaks, Panama, Bahamas,
  Paradise and Pandora Papers. Addresses are free text. Geocoding is an
  open decision (HANDOFF 1).
- Verified 2026-12-11: the zip resolves HTTP 200, 73,067,934 bytes,
  last-modified 2026-12-07. It was not downloaded in full (too large);
  its central directory and the first rows of `nodes-addresses.csv` were
  read instead, via partial HTTP range requests (under 100 KB fetched in
  total). `nodes-addresses.csv` columns: `node_id`, `address`, `name`,
  `countries`, `country_codes`, `sourceID`, `valid_until`, `note`.
  `address` is a single free-text string with no separate street/city/
  postal fields; `countries` and `country_codes` are structured and
  reliable at country level; `name` is usually empty for address
  records; there are no coordinates. This confirms the free-text nature
  of addresses for HANDOFF open decision 1: country-level geocoding from
  `country_codes` is straightforward, street-level geocoding needs
  parsing the free-text `address` field. The decision between those
  options is left to the maintainer. The zip also contains
  `nodes-entities.csv`, `nodes-officers.csv`, `nodes-intermediaries.csv`,
  `nodes-others.csv` and `relationships.csv`, not inspected in this
  pass.

## Frontlines: link-only

| Source | Terms (quoted) | Notes |
|---|---|---|
| DeepStateMap (https://deepstatemap.live) | License page https://deepstatemap.live/license-en.html: "Unauthorized distribution, publication, proxying, or other methods of transferring the API to third parties are prohibited." Commercial use requires prior approval **[A]**, re-confirmed verbatim 2026-12-11 (HTTP 200) | `https://deepstatemap.live/api/history/last` returned GeoJSON (HTTP 200) **[A]**, re-confirmed 2026-12-11. The third-party mirror cyterat/deepstate-map-data (GPL-3.0) does not override the upstream terms. Copyright Holder is DEEPSTATEUATECH LLC; commercial API requests go through https://api.deepstatemap.live/request |
| ISW / CTP Ukraine control of terrain | Item license: "This geodata is the exclusive intellectual property of the Institute for the Study of War (ISW). You may not use this geodata without the written consent of ISW." **[A]** (ArcGIS item 9f04944a2fe84edab9da31750c2b15eb), re-confirmed verbatim 2026-12-11 via the ArcGIS REST API (HTTP 200) | Layers on services5.arcgis.com, org `SaBe5HMtmnbqSWlu`, owner `gbarros_understandingwar`. Includes `VIEW_RussiaCoTinUkraine_V3`, `AssessedRussianAdvanceInUkraine_V2_view`, `ClaimedRussianTerritoryinUkraine_V2_view` and `RUAF_Field_Fortifications_Polylines`. The producer's own page, https://www.understandingwar.org/, returns HTTP 403 to automated fetch tools; this could not be verified by automated means and was not bypassed |

A link-only collection's README names the open alternative. There is no
open frontline dataset. The closest open alternative in this catalog for
both `deepstatemap` and `isw-control-of-terrain` is
`conflict-events/ucdp-ged` (CC BY 4.0, open, curated conflict-event
points), with `signals/firms-conflict-fires` (open, a Portolan FIRMS
slice, point fire detections) as a second proxy for front-line activity.
Neither is a territory-control polygon layer, because no open one
exists; say so plainly in each README, and link both.

## Rejected

| Source | Reason |
|---|---|
| Liveuamap | Checked 2026-12-11: no Terms of Service or License page was found on liveuamap.com. The API pricing page (https://liveuamap.com/promo/api) lists paid tiers only -- "Pro: $150 / mo" (200 requests/day) and "Enterprise: Starting $1000 / mo" (1500 requests/day) -- with no free bulk-data tier and no explicit redistribution terms beyond the paywall. Confirmed commercial; "restrictive terms" beyond the paywall could not be verified because no terms text exists to read. |
| Conflict Ecology damage portal (Scher & Van Den Hoek) | "open-access" but gated; license unknown. Email data@conflict-ecology.org (outreach) |
| ASPI Xinjiang Data Project facilities | no license found (outreach) |
| Forensic Architecture gaza-public-data | no license, which means all rights reserved |
| OCCRP Aleph | access by application |
| Airwars | data by request |
| Texty datasets | no license; little geodata |
