# Research: shadow fleet and sanctions

Research date: 2026-12-11, plus the June 2026 GUR build. Tags: **[A]**,
**[R]**, **UNVERIFIED**, and **[D]** for derived from the v0.1 data.

## GUR war-sanctions portal (rights-reserved, tier 1)

- Publisher: Defence Intelligence of Ukraine (HUR/GUR), War & Sanctions
  portal, https://war-sanctions.gur.gov.ua.
- Sections listed on the site **[A]**:
  - vessels and the shadow fleet;
  - ship masters;
  - aircraft;
  - components in weapons;
  - unmanned systems;
  - Rostec;
  - propagandists and others.

  The footer has an "API" link that has not been explored. A tier 2 lead.
- License: none found on the site. The v0.1 RIGHTS.md text
  (`gur-v0.1-metadata/RIGHTS.md`): "Source data © Defence Intelligence of
  Ukraine (GUR) ... No open license is asserted by the source; all rights
  remain with GUR. Attribution required. ... Coordinates are GUR-provided
  and not independently verified. The masters table contains personal
  data." The maintainer decided on 2026-12-11 to publish under
  `rights-reserved` and drop `dob` and `tin`.
- v0.1 build (June 2026), scraped from listing and detail pages **[D]**:

  | Table | Rows | Geometry |
  |---|---|---|
  | vessels | 1,404 | none (port links only) |
  | ports | 1,244 | point (`lat`, `lng`) |
  | visits | 19,678 | point (port location) |
  | companies | 1,518 | none |
  | masters | 534 | none |

- Vessel columns (v0.1):
  - identifiers: `imo`, `gur_id`, `name`, `updated_date`;
  - registration: `flag_current`, `mmsi`, `call_sign`;
  - ship: `vessel_type`, `length_m`, `gross_tonnage`, `dwt`, `build_year`,
    `builder`, `builder_country`;
  - history: `former_names`, `former_flags`;
  - `category`, `p_and_i_club`;
  - sanctions: `sanctioned_by`, `sanctions`, `sanctions_lifted`;
  - behavior: `ais_shutdown`, `calling_at_russian_ports`,
    `visited_ports`, `visited_port_ids`, `false_data`;
  - management: `ship_owner`, `commercial_manager`, the safety
    manager, and others.

  The full descriptions are in `gur-v0.1-metadata/vessels/collection.json`.
  `builder_country` is an INTEGER in v0.1. Decode it, or find out what it
  is.
- Join keys:
  - `imo`, to OFAC, UK and AIS;
  - `mmsi`, to AIS and the MMSI flag-state table in maritime-data-catalog;
  - `port_id`, linking ports and visits;
  - `company_imo`, the IMO company number;
  - `vessel_gur_id`, linking masters.
- Port names should match NGA World Port Index or UN/LOCODE in
  maritime-data-catalog. Do this as a derived column with a match
  confidence.

## OFAC SDN and Consolidated (open, tier 1)

- Treasury Sanctions List Service: https://sanctionslist.ofac.treas.gov/.
  Advanced XML, flat files and CSV. The list includes "maritime vessels
  and aircraft" **[A]**.
- Vessel records carry IMO, call sign, flag, tonnage and owner
  **UNVERIFIED**. Aircraft records carry tail number, serial and model
  **UNVERIFIED**.
- License: no text on the page. US Government work, public domain under
  17 U.S.C. 105, **UNVERIFIED**. Confirm before publishing.
- No geometry. The collection is tabular and joins to `gur-vessels` and
  `gur-port-visits` on IMO.

## UK Sanctions List (FCDO) (open, tier 1)

- The GOV.UK page says it is "licensed under the terms of the Open
  Government Licence v3.0 except where otherwise stated" **[R]**. The
  OFSI Consolidated List closed on 2026-01-28 **[R]**, so use the FCDO
  UK Sanctions List.
- CSV, XML and ODS. Ship IMO is included **[R]**. Confirm the format list
  on the page.

## EU, UN, Canada, Australia (tier 2 leads)

- EU Financial Sanctions Files: CSV and XML on data.europa.eu. Covers
  people and entities only. **Vessels are not in the FSF.** They appear
  only in Official Journal annexes **[R]**.
- UN SC Consolidated List, Canada SEMA, Australia DFAT: likely open with
  attribution, **UNVERIFIED**.

## Rejected or link-only

| Source | Verdict | Reason |
|---|---|---|
| OpenSanctions | rejected (mention in the README) | "Creative Commons 4.0 Attribution NonCommercial" **[A]** (https://www.opensanctions.org/licensing/). Commercial use is paid. Use the primary lists |
| KSE Institute shadow-fleet tracker | rejected | PDFs only, built on Kpler and Equasis data |
| GPSJam / ADS-B Exchange / airplanes.live | rejected | no license or restrictive terms. adsb.lol's history is ODbL **[R]**, a possible later GNSS-interference build |

## Crosswalk (tier 3)

`sanctioned-vessels`: one row per IMO across GUR, OFAC and UK, with
- `listed_by` (an array);
- the first listing date per list;
- the latest name and flag;
- the last GUR port visit (geometry).

License: the most restrictive input, which is `rights-reserved`, because
of GUR.
