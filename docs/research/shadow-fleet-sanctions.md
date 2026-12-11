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
  Re-verified 2026-12-11 by reading the live nav on
  https://war-sanctions.gur.gov.ua/en: the current grouped sections are
  Components in Weapons (weapon, components, companies), Logistics of War
  (ships, shadow-fleet, captains), Aggressor's Military-Industrial Complex
  (tools, uav/companies, rostec, executives, scientists/persons) and Agents
  of Influence (propaganda/persons). There is **no distinct "aircraft"
  section**: `https://war-sanctions.gur.gov.ua/en/transport/aircraft`
  returns 404. The `gur-aircraft` tier-2 lead in the registry could not be
  confirmed to exist; it may have been retired since BUILDER_BRIEF step 7
  was written, or "aircraft" there may refer to engines and parts tracked
  under "components". Two sections named in BUILDER_BRIEF were not
  previously in the registry and have been added: unmanned systems at
  https://war-sanctions.gur.gov.ua/en/uav/companies (179 legal entities,
  216 UAV, updated 08.12.2026) and Rostec at
  https://war-sanctions.gur.gov.ua/en/rostec (836 legal entities, as of
  23.11.2026). "Components in weapons" is two sections, not one:
  https://war-sanctions.gur.gov.ua/en/components/weapon (218 weapon units,
  6,377 components, updated 07.12.2026) and
  https://war-sanctions.gur.gov.ua/en/components/companies (enterprise
  list; its page header also read "6,377 total enterprises" in this pass,
  the same number as the components count, which looks like a misread and
  needs a human recheck of the live "Total number" banner before a builder
  trusts it).
- License: none found on the site. Re-checked 2026-12-11: the homepage
  (`/en`) and the Rostec section footer show only navigation and social
  links, no terms, copyright or reuse text of any kind. This is the
  evidence for the rights-reserved decision, not an assumption. A takedown
  contact was not found on the site itself either; the best available
  contact is `war-sanctions@gur.gov.ua`, reported by statewatch.org.ua in
  coverage of the portal's 2026 relaunch
  (https://statewatch.org.ua/en/publications/novyny/sanktsii/hur-perezapustylo-portal-viyna-i-sanktsii).
  That contact is researched, not attested: it was not seen on a
  GUR-owned page in this pass, so confirm it directly before publishing
  the rights-reserved notice. The v0.1 RIGHTS.md text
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

  Re-checked 2026-12-11 on the live captains listing
  (https://war-sanctions.gur.gov.ua/en/transport/captains): 545 masters,
  up from 534 in the June 2026 v0.1 build. The page publishes these
  labeled fields per card: Name, Date and place of birth, TIN,
  Citizenship, Master of the vessel, Category of the vessel, Sanctions.
  HANDOFF decision 2 drops Date and place of birth (dob) and TIN; the
  catalog keeps Name, Citizenship, Master of the vessel and should also
  keep Category of the vessel and Sanctions, both non-personal and
  currently published. `tools/gur/parse_masters.py` as ported only
  extracts name, dob, tin, citizenship and vessel_name; it does not yet
  parse Category of the vessel or Sanctions, so the builder needs to
  extend it before those two published fields can be kept.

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
- Verified 2026-12-11 directly from the live file. The current canonical
  Advanced XML endpoint is
  `https://www.treasury.gov/ofac/downloads/sanctions/1.0/sdn_advanced.xml`
  (200, about 53 MB). The legacy `sdn_advanced.xml` path with no version
  segment now 404s; `sdn.csv`, `sdn.xml` and `consolidated/consolidated.xml`
  still redirect through the Sanctions List Service and resolve. A page
  that returns HTTP 200 is not proof it is live: the old static mirror at
  `sanctionslist.ofac.treas.gov/Home/static/sdn_advanced.xml` answers 200
  but its body is an S3 "NoSuchKey" error.

  Reading the file's own `<ReferenceValueSets>` and sample records gives
  the real field names. A row is a Vessel when `<Profile
  PartySubTypeID="1">` under `PartyTypeID` 4 ("Transport"); Aircraft is
  `PartySubTypeID="2"` under the same `PartyTypeID`. The IMO number is an
  `<IDRegDocument IDRegDocTypeID="1626">` ("Vessel Registration
  Identification"), holding text like `IMO 9013701` (confirmed against
  several sample records). Call sign is `FeatureTypeID` 1 ("Vessel Call
  Sign"); flag is 3 ("Vessel Flag"); tonnage is 5 ("Vessel Tonnage") and 6
  ("Vessel Gross Registered Tonnage"); owner is 4 ("Vessel Owner"); vessel
  type is 2; year of build is 967. Aircraft tail number is `FeatureTypeID`
  64 ("Aircraft Tail Number"); construction/serial number is 44 ("Aircraft
  Construction Number (also called L/N or S/N or F/N)") and 50 ("Aircraft
  Manufacturer's Serial Number (MSN)"), or `IDRegDocTypeID` 1623
  ("Aircraft Serial Identification"); manufacture date is `FeatureTypeID`
  45 ("Aircraft Manufacture Date"); model is 47; operator is 48. No
  separate public XSD or data-dictionary PDF enumerating these names was
  found; the FAQ PDF at
  https://ofac.treasury.gov/system/files/126/sdn_advanced_notes.pdf
  explains the XML's general structure but not individual feature names.
- License: no OFAC- or Treasury-specific statement found. Checked
  https://home.treasury.gov/subfooter/site-policies-and-notices and OFAC's
  FAQ pages on 2026-12-11; neither uses the words "copyright" or "public
  domain". The general federal rule applies instead, per
  https://www.usa.gov/government-copyright: "Government work is something
  created by a U.S. government officer or employee as part of their
  official duties" and carries no copyright, but "not everything that
  appears on a federal government website is a government work." Publish
  as open on that general rule, with that caveat recorded, rather than on
  an OFAC-specific statement, since none was found.
- Update cadence: no fixed schedule is published. OFAC FAQ 89
  (https://ofac.treasury.gov/faqs/89) confirms the list is comprehensive
  and each download is a full replace, not a delta: "Database
  administrators can overwrite any old data in their systems with the
  latest versions of the list's data files."
- No geometry. The collection is tabular and joins to `gur-vessels` and
  `gur-port-visits` on IMO, after stripping OFAC's `IMO ` text prefix.

## UK Sanctions List (FCDO) (open, tier 1)

- Verified 2026-12-11 on
  https://www.gov.uk/government/publications/the-uk-sanctions-list: "All
  content is available under the Open Government Licence v3.0, except
  where otherwise stated", with "© Crown copyright" **[A]**. The same page
  confirms the OFSI Consolidated List of Asset Freeze Targets closed
  2026-01-28 and is no longer updated: "The UK Sanctions List is now the
  only source for all UK sanctions designations." **[A]** The OFSI list's
  old CSV endpoint now 404s.
- Current download endpoints, confirmed 200 on 2026-12-11:
  `https://sanctionslist.fcdo.gov.uk/docs/UK-Sanctions-List.csv`,
  `.xml` and `.ods`. The full format list, per
  https://www.gov.uk/guidance/format-guide-for-the-uk-sanctions-list
  (also 200), is CSV, XML (with an accompanying schema file), ODS, ODT,
  HTML, PDF and TXT **[A]**.
- Ships, individuals and entities share one name field, "Name 6" ("The
  last name/surname of the individual OR the full name of the entity or
  ship"). The IMO number has its own field, "IMO number": "a unique
  identifier assigned to each ship by the International Maritime
  Organization (IMO). It consists of three letters 'IMO' followed by a
  seven-digit number, which remains unchanged even if the ship's name,
  ownership, or flag changes." **[A]** Both sit in the "Other Information"
  field group with current/previous owner-operator, flag, vessel type,
  tonnage, length, build year and hull identification number. The IMO
  number here is a bare 7-digit value, unlike OFAC's "IMO 1234567" text.
- Update cadence: no fixed schedule stated. Designations are added,
  varied or revoked as they occur, and each row carries its own "Last
  Updated" date.

## EU, UN, Canada, Australia (tier 2 leads)

- EU Financial Sanctions Files: CSV and XML on data.europa.eu. Covers
  people and entities only. **Vessels are not in the FSF.** They appear
  only in Official Journal annexes **[R]**.
- UN SC Consolidated List, Canada SEMA, Australia DFAT: likely open with
  attribution, **UNVERIFIED**. Not checked in the 2026-12-11 pass, which
  was scoped to the two tier-1 open sources (OFAC, UK) and the GUR
  sections; still needs a licence check before any of these three is
  built.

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

Join key, verified 2026-12-11: `imo` is present and populated in all
three sources. GUR vessel rows carry an `imo` column (see the vessel
columns list above). OFAC carries it as `IDRegDocTypeID` 1626 ("Vessel
Registration Identification"), text formatted `IMO 9013701`; strip the
`IMO ` prefix before joining. The UK Sanctions List carries it as its own
"IMO number" field, a bare 7-digit number. Could not verify what share of
rows in each source lack an IMO number from a documentation or listing
page alone; that needs a count against the full downloaded data at build
time, not an estimate here.
