# OSINT catalog

[Open in data browser](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/osint-catalog/catalog.json) · [Source repository](https://github.com/portolan-mirrors/osint-catalog) · [Report a problem](https://github.com/portolan-mirrors/osint-catalog/issues) · [Hosting repository](https://source.coop/portolan-mirrors/osint-catalog)

Open-source-intelligence geodata for conflict and political violence, converted to cloud-native GeoParquet, PMTiles and Cloud-Optimized GeoTIFF, so a reported event can be joined to everything else that happened near it. The groups: conflict events (UCDP GED and Candidate, POLECAT, the Crowd Counting Consortium, VIEWS forecasts), the GDELT 2.0 event archive, the shadow fleet and sanctions lists (GUR, OFAC, the UK), satellite damage assessments (UNOSAT slices), OSINT investigations (Bellingcat, CIR Sudan Witness, GeoConfirmed, ICIJ Offshore Leaks), frontlines (DeepStateMap, ISW, both link-only), and conflict signals (a FIRMS fire-detection slice, Ukraine air-raid alerts). A reference group holds no data of its own: it points at the upstream Portolan catalogs this one joins to. Four collection modes state how a collection got here: `mirror`, `slice` of an upstream Portolan catalog, `reference` to one, or `link-only` when a producer's terms forbid mirroring. Licenses differ by collection, from public domain to a producer's own rights-reserved terms; the Licenses section below tabulates every one. The [agent guide](AGENTS.md) documents the join patterns and the rules every collection follows.

14 of 48 planned collections built, 1,271,654 rows, across
8 groups.

## Which collection do I want?

| Collection | Group | Mode | Class | Use it for |
|---|---|---|---|---|
| `all-conflict-events` (not yet built; [registry entry](https://github.com/portolan-mirrors/osint-catalog/blob/main/tools/sources.d/_featured.json)) | — (root) | `mirror` | `share-alike` | one merged table of conflict events from UCDP GED and Candidate, the GDELT conflict slice, POLECAT and the Crowd Counting Consortium, with a common event core. It is the entry point for the catalog's founding question: what happened here, when, and who reported it. It carries open and share-alike input only, so the featured layer stays usable by anyone. |
| [UCDP Georeferenced Event Dataset (GED)](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/osint-catalog/conflict-events/ucdp-ged/collection.json) | Conflict events | `mirror` | `open` | the curated conflict-event anchor: UCDP's hand-coded Georeferenced Event Dataset, with a location-precision code and a fatality count by actor type on every row. Open under CC BY 4.0, and the base table the other conflict-events collections compare against. |
| [UCDP Candidate Events Dataset](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/osint-catalog/conflict-events/ucdp-candidate/collection.json) | Conflict events | `mirror` | `open` | UCDP Candidate Events Dataset 26.0.x (monthly); point geometry; release 26.0.10, monthly |
| `conflict-events/ucdp-violent-political-protest` (not yet built; [registry entry](https://github.com/portolan-mirrors/osint-catalog/blob/main/tools/sources.d/conflict-events.json)) | Conflict events | `mirror` | `open` | UCDP Violent Political Protest GED; point geometry |
| `conflict-events/polecat` (not yet built; [registry entry](https://github.com/portolan-mirrors/osint-catalog/blob/main/tools/sources.d/conflict-events.json)) | Conflict events | `mirror` | `noncommercial` | POLECAT Weekly Data (PLOVER-coded, NGEC project); point geometry |
| `conflict-events/crowd-counting-consortium` (not yet built; [registry entry](https://github.com/portolan-mirrors/osint-catalog/blob/main/tools/sources.d/conflict-events.json)) | Conflict events | `mirror` | `open` | Crowd Counting Consortium protest events (US, 2017-); point geometry |
| `conflict-events/priogrid-cells` (not yet built; [registry entry](https://github.com/portolan-mirrors/osint-catalog/blob/main/tools/sources.d/conflict-events.json)) | Conflict events | `mirror` | `open` | PRIO-GRID 0.5 degree cells; polygon geometry |
| `conflict-events/views-forecasts` (not yet built; [registry entry](https://github.com/portolan-mirrors/osint-catalog/blob/main/tools/sources.d/conflict-events.json)) | Conflict events | `mirror` | `share-alike` | VIEWS fatality forecasts, PRIO-GRID-month; joined to priogrid-cells on priogrid_gid; polygon geometry |
| `gdelt/gdelt-events` (not yet built; [registry entry](https://github.com/portolan-mirrors/osint-catalog/blob/main/tools/sources.d/gdelt.json)) | GDELT event archive | `mirror` | `open` | GDELT 2.0 Event Database (full, 2015-); point geometry |
| `gdelt/gdelt-conflict-events` (not yet built; [registry entry](https://github.com/portolan-mirrors/osint-catalog/blob/main/tools/sources.d/gdelt.json)) | GDELT event archive | `mirror` | `open` | the GDELT 2.0 event stream filtered to the CAMEO root codes for protest, political violence and conflict, with geolocated rows only. The closest thing to a global, near-real-time feed on the question this catalog asks. |
| `gdelt/gdelt-event-grid` (not yet built; [registry entry](https://github.com/portolan-mirrors/osint-catalog/blob/main/tools/sources.d/gdelt.json)) | GDELT event archive | `mirror` | `open` | GDELT events aggregated to H3 r4/r6 per month; joins worldpop-h3 on the H3 cell; polygon geometry |
| `gdelt/gdelt-mentions` (not yet built; [registry entry](https://github.com/portolan-mirrors/osint-catalog/blob/main/tools/sources.d/gdelt.json)) | GDELT event archive | `mirror` | `open` | GDELT 2.0 Mentions for conflict events; none geometry |
| `gdelt/gdelt-gkg-conflict` (not yet built; [registry entry](https://github.com/portolan-mirrors/osint-catalog/blob/main/tools/sources.d/gdelt.json)) | GDELT event archive | `mirror` | `open` | GDELT GKG 2.1 (slim, no GCAM) for conflict-event articles; none geometry |
| `gdelt/gdelt-gkg-locations` (not yet built; [registry entry](https://github.com/portolan-mirrors/osint-catalog/blob/main/tools/sources.d/gdelt.json)) | GDELT event archive | `mirror` | `open` | GDELT GKG place mentions for conflict-event articles; point geometry |
| `gdelt/gdelt-gkg` (not yet built; [registry entry](https://github.com/portolan-mirrors/osint-catalog/blob/main/tools/sources.d/gdelt.json)) | GDELT event archive | `link-only` | `open` | GDELT GKG 2.1, full (link-only for size); none geometry |
| [GUR shadow fleet: vessels](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/osint-catalog/shadow-fleet-sanctions/gur-vessels/collection.json) | Shadow fleet and sanctions | `mirror` | `rights-reserved` | GUR War & Sanctions: shadow-fleet vessels; multipoint geometry |
| [GUR shadow fleet: ports visited](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/osint-catalog/shadow-fleet-sanctions/gur-ports/collection.json) | Shadow fleet and sanctions | `mirror` | `rights-reserved` | GUR War & Sanctions: ports called at by listed vessels; point geometry |
| [GUR shadow fleet: port visits](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/osint-catalog/shadow-fleet-sanctions/gur-port-visits/collection.json) | Shadow fleet and sanctions | `mirror` | `rights-reserved` | the record of a sanctioned or shadow-fleet vessel calling at a named port, with a date and a position. It carries GUR's rights-reserved sanctions designation and is the table the catalog's founding join runs against: which ships called near a conflict event. |
| [GUR shadow fleet: owners, managers and operators](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/osint-catalog/shadow-fleet-sanctions/gur-companies/collection.json) | Shadow fleet and sanctions | `mirror` | `rights-reserved` | GUR War & Sanctions: owners, managers and operators; none geometry |
| [GUR shadow fleet: ship masters](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/osint-catalog/shadow-fleet-sanctions/gur-masters/collection.json) | Shadow fleet and sanctions | `mirror` | `rights-reserved` | GUR War & Sanctions: ship masters (dob and tin dropped); none geometry |
| [OFAC SDN list: vessels and aircraft](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/osint-catalog/shadow-fleet-sanctions/ofac-sdn-vessels-aircraft/collection.json) | Shadow fleet and sanctions | `mirror` | `open` | OFAC SDN and Consolidated lists: vessels and aircraft; IMO join to gur-vessels and the UK list. OFAC's IDRegistrationNo is usually the string 'IMO 9013701'; strip the 'IMO ' prefix before joining on the bare digits GUR and the UK list use. Built 2026-12-11: a handful of IDRegDocument rows under the same type (1626) do not fit this pattern at all -- two carry a non-IMO registry number ('RS 130280') and one a too-short number ('15411'); the builder's tools/collections/sanctions_common.clean_imo leaves those as no IMO rather than keeping the raw text.; none geometry |
| [UK Sanctions List: ships](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/osint-catalog/shadow-fleet-sanctions/uk-sanctions-list/collection.json) | Shadow fleet and sanctions | `mirror` | `open` | UK Sanctions List (FCDO): designated ships and entities; IMO join via the 'IMO number' field. Built 2026-12-11 against the live CSV (Report Date 11-Dec-2026): of 693 distinct non-blank values, 658 are 'IMO' immediately followed by 7 digits with NO space ('IMO9562233'), and 35 are a bare 7-digit number with no prefix at all. Neither form matches the draft note's claim of a bare 7-digit field with no prefix. tools/collections/sanctions_common.clean_imo strips an optional 'IMO' prefix (any spacing, case-insensitive) and keeps the result only when it is exactly 7 digits.; none geometry |
| `shadow-fleet-sanctions/sanctioned-vessels` (not yet built; [registry entry](https://github.com/portolan-mirrors/osint-catalog/blob/main/tools/sources.d/shadow-fleet-sanctions.json)) | Shadow fleet and sanctions | `mirror` | `rights-reserved` | Sanctioned vessels crosswalk (GUR, OFAC, UK) by IMO; point geometry |
| `shadow-fleet-sanctions/gur-aircraft` (not yet built; [registry entry](https://github.com/portolan-mirrors/osint-catalog/blob/main/tools/sources.d/shadow-fleet-sanctions.json)) | Shadow fleet and sanctions | `mirror` | `rights-reserved` | GUR War & Sanctions: aircraft (lead, not confirmed to exist); none geometry |
| `shadow-fleet-sanctions/gur-weapon-components` (not yet built; [registry entry](https://github.com/portolan-mirrors/osint-catalog/blob/main/tools/sources.d/shadow-fleet-sanctions.json)) | Shadow fleet and sanctions | `mirror` | `rights-reserved` | GUR War & Sanctions: foreign components in Russian weapons (lead); none geometry |
| `shadow-fleet-sanctions/gur-unmanned-systems` (not yet built; [registry entry](https://github.com/portolan-mirrors/osint-catalog/blob/main/tools/sources.d/shadow-fleet-sanctions.json)) | Shadow fleet and sanctions | `mirror` | `rights-reserved` | GUR War & Sanctions: Russian UAV-manufacturer enterprises (lead); none geometry |
| `shadow-fleet-sanctions/gur-rostec` (not yet built; [registry entry](https://github.com/portolan-mirrors/osint-catalog/blob/main/tools/sources.d/shadow-fleet-sanctions.json)) | Shadow fleet and sanctions | `mirror` | `rights-reserved` | GUR War & Sanctions: Rostec-affiliated enterprises (lead); none geometry |
| [UNOSAT damage assessment: Gaza Strip](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/osint-catalog/damage-assessments/unosat-gaza-damage/collection.json) | Damage assessments | `slice` | `share-alike` | UNOSAT's own satellite damage assessment for Gaza, sliced from the Portolan UNOSAT Rapid Mapping Archive down to this conflict's event codes. Share-alike, and the clearest answer to was there damage here. |
| [UNOSAT damage assessment: Ukraine](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/osint-catalog/damage-assessments/unosat-ukraine-damage/collection.json) | Damage assessments | `slice` | `share-alike` | UNOSAT damage assessments: Ukraine; point geometry |
| `damage-assessments/unosat-sudan-damage` (not yet built; [registry entry](https://github.com/portolan-mirrors/osint-catalog/blob/main/tools/sources.d/damage-assessments.json)) | Damage assessments | `slice` | `share-alike` | UNOSAT damage assessments: Sudan; polygon geometry |
| `damage-assessments/unosat-syria-damage` (not yet built; [registry entry](https://github.com/portolan-mirrors/osint-catalog/blob/main/tools/sources.d/damage-assessments.json)) | Damage assessments | `slice` | `share-alike` | UNOSAT damage assessments: Syria; point geometry |
| `damage-assessments/copernicus-ems-conflict` (not yet built; [registry entry](https://github.com/portolan-mirrors/osint-catalog/blob/main/tools/sources.d/damage-assessments.json)) | Damage assessments | `mirror` | `open` | Copernicus EMS rapid mapping, conflict activations; polygon geometry |
| [Bellingcat: civilian harm in Ukraine](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/osint-catalog/investigations/bellingcat-ukraine-civilian-harm/collection.json) | OSINT investigations | `mirror` | `rights-reserved` | Bellingcat's geolocated record of civilian harm in Ukraine, each incident tied to footage its team verified. Bellingcat grants no license for this export, so the catalog mirrors it rights-reserved, with attribution and a takedown contact, for research and journalism use. |
| `investigations/cir-sudan-witness` (not yet built; [registry entry](https://github.com/portolan-mirrors/osint-catalog/blob/main/tools/sources.d/investigations.json)) | OSINT investigations | `mirror` | `rights-reserved` | CIR Sudan Witness incidents; point geometry |
| `investigations/geoconfirmed` (not yet built; [registry entry](https://github.com/portolan-mirrors/osint-catalog/blob/main/tools/sources.d/investigations.json)) | OSINT investigations | `mirror` | `rights-reserved` | GeoConfirmed geolocated footage; point geometry |
| `investigations/icij-offshore-leaks` (not yet built; [registry entry](https://github.com/portolan-mirrors/osint-catalog/blob/main/tools/sources.d/investigations.json)) | OSINT investigations | `mirror` | `share-alike` | ICIJ Offshore Leaks Database; point geometry |
| [DeepStateMap: occupied territory and frontline (link-only)](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/osint-catalog/frontlines/deepstatemap/collection.json) | Frontlines | `link-only` | `link-only` | the day-by-day assessed frontline and occupied-territory polygon for Ukraine, the layer most conflict-event positions are read against. DeepState's terms forbid redistribution and proxying, so this is a link-only pointer to DeepStateMap's own map, not a mirrored layer. |
| [ISW/CTP assessed control of terrain in Ukraine (link-only)](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/osint-catalog/frontlines/isw-control-of-terrain/collection.json) | Frontlines | `link-only` | `link-only` | ISW/CTP assessed control of terrain in Ukraine; polygon geometry |
| `signals/firms-conflict-fires` (not yet built; [registry entry](https://github.com/portolan-mirrors/osint-catalog/blob/main/tools/sources.d/signals.json)) | Conflict signals | `slice` | `open` | NASA FIRMS VIIRS fire detections, sliced from the Portolan FIRMS catalog down to four conflict-zone bounding boxes. CC0, and the fastest way to check whether there was a fire near an event on the day it was reported. |
| `signals/ukraine-air-raid-alerts` (not yet built; [registry entry](https://github.com/portolan-mirrors/osint-catalog/blob/main/tools/sources.d/signals.json)) | Conflict signals | `mirror` | `open` | Ukraine air-raid alert history (official and volunteer); names joined to Fieldmaps subnational UKR ADM1-3; polygon geometry |
| `reference/ref-fieldmaps-admin` (not yet built; [registry entry](https://github.com/portolan-mirrors/osint-catalog/blob/main/tools/sources.d/reference.json)) | Reference layers | `reference` | `open` | Reference: fieldmaps-subnational (ADM1-ADM4); various geometry |
| `reference/ref-ghsl-population` (not yet built; [registry entry](https://github.com/portolan-mirrors/osint-catalog/blob/main/tools/sources.d/reference.json)) | Reference layers | `reference` | `open` | Reference: ghsl (pop-2025); various geometry |
| `reference/ref-worldpop-h3` (not yet built; [registry entry](https://github.com/portolan-mirrors/osint-catalog/blob/main/tools/sources.d/reference.json)) | Reference layers | `reference` | `open` | Reference: worldpop-h3 (worldpop_2025); various geometry |
| `reference/ref-gem-energy` (not yet built; [registry entry](https://github.com/portolan-mirrors/osint-catalog/blob/main/tools/sources.d/reference.json)) | Reference layers | `reference` | `open` | Reference: global-energy-monitor-catalog (power plants, LNG terminals, pipelines); various geometry |
| `reference/ref-overture` (not yet built; [registry entry](https://github.com/portolan-mirrors/osint-catalog/blob/main/tools/sources.d/reference.json)) | Reference layers | `reference` | `open` | Reference: overture-portolan (building, place, division); various geometry |
| `reference/ref-unosat` (not yet built; [registry entry](https://github.com/portolan-mirrors/osint-catalog/blob/main/tools/sources.d/reference.json)) | Reference layers | `reference` | `open` | Reference: unosat (all events); various geometry |
| `reference/ref-firms` (not yet built; [registry entry](https://github.com/portolan-mirrors/osint-catalog/blob/main/tools/sources.d/reference.json)) | Reference layers | `reference` | `open` | Reference: nasa-firms-active-fire (detections); various geometry |
| `reference/ref-maritime` (not yet built; [registry entry](https://github.com/portolan-mirrors/osint-catalog/blob/main/tools/sources.d/reference.json)) | Reference layers | `reference` | `open` | Reference: maritime-data-catalog (ports, maritime-zones-lookup); various geometry |

An unbuilt collection is linked to its registry entry rather than to a README or
collection.json that does not exist yet (`tools/sources.d/*.json`). The tables below,
one per group, list what is actually built today.

## Collections

### [Conflict events](conflict-events/README.md)

| Collection | Source | License | Class | Rows | Docs |
|---|---|---|---|---:|---|
| [UCDP Georeferenced Event Dataset (GED)](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/osint-catalog/conflict-events/ucdp-ged/collection.json) | [UCDP Georeferenced Event Dataset (GED) Global 26.1](https://ucdp.uu.se/downloads/) | [license](https://creativecommons.org/licenses/by/4.0/) | `open` | 417,968 | [README](https://github.com/portolan-mirrors/osint-catalog/blob/main/catalog/conflict-events/ucdp-ged/README.md) · [agent guide](https://github.com/portolan-mirrors/osint-catalog/blob/main/catalog/conflict-events/ucdp-ged/AGENTS.md) |
| [UCDP Candidate Events Dataset](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/osint-catalog/conflict-events/ucdp-candidate/collection.json) | [UCDP Candidate Events Dataset 26.0.x (monthly)](https://ucdp.uu.se/downloads/) | [license](https://creativecommons.org/licenses/by/4.0/) | `open` | 2,418 | [README](https://github.com/portolan-mirrors/osint-catalog/blob/main/catalog/conflict-events/ucdp-candidate/README.md) · [agent guide](https://github.com/portolan-mirrors/osint-catalog/blob/main/catalog/conflict-events/ucdp-candidate/AGENTS.md) |

### [GDELT event archive](gdelt/README.md)

| Collection | Source | License | Class | Rows | Docs |
|---|---|---|---|---:|---|
| *none built yet* | — | — | — | — | — |

### [Shadow fleet and sanctions](shadow-fleet-sanctions/README.md)

| Collection | Source | License | Class | Rows | Docs |
|---|---|---|---|---:|---|
| [GUR shadow fleet: vessels](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/osint-catalog/shadow-fleet-sanctions/gur-vessels/collection.json) | [GUR War & Sanctions: shadow-fleet vessels](https://war-sanctions.gur.gov.ua) | other | `rights-reserved` | 1,488 | [README](https://github.com/portolan-mirrors/osint-catalog/blob/main/catalog/shadow-fleet-sanctions/gur-vessels/README.md) · [agent guide](https://github.com/portolan-mirrors/osint-catalog/blob/main/catalog/shadow-fleet-sanctions/gur-vessels/AGENTS.md) |
| [GUR shadow fleet: ports visited](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/osint-catalog/shadow-fleet-sanctions/gur-ports/collection.json) | [GUR War & Sanctions: ports called at by listed vessels](https://war-sanctions.gur.gov.ua) | other | `rights-reserved` | 1,286 | [README](https://github.com/portolan-mirrors/osint-catalog/blob/main/catalog/shadow-fleet-sanctions/gur-ports/README.md) · [agent guide](https://github.com/portolan-mirrors/osint-catalog/blob/main/catalog/shadow-fleet-sanctions/gur-ports/AGENTS.md) |
| [GUR shadow fleet: port visits](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/osint-catalog/shadow-fleet-sanctions/gur-port-visits/collection.json) | [GUR War & Sanctions: vessel port visits](https://war-sanctions.gur.gov.ua) | other | `rights-reserved` | 20,987 | [README](https://github.com/portolan-mirrors/osint-catalog/blob/main/catalog/shadow-fleet-sanctions/gur-port-visits/README.md) · [agent guide](https://github.com/portolan-mirrors/osint-catalog/blob/main/catalog/shadow-fleet-sanctions/gur-port-visits/AGENTS.md) |
| [GUR shadow fleet: owners, managers and operators](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/osint-catalog/shadow-fleet-sanctions/gur-companies/collection.json) | [GUR War & Sanctions: owners, managers and operators](https://war-sanctions.gur.gov.ua) | other | `rights-reserved` | 1,529 | [README](https://github.com/portolan-mirrors/osint-catalog/blob/main/catalog/shadow-fleet-sanctions/gur-companies/README.md) · [agent guide](https://github.com/portolan-mirrors/osint-catalog/blob/main/catalog/shadow-fleet-sanctions/gur-companies/AGENTS.md) |
| [GUR shadow fleet: ship masters](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/osint-catalog/shadow-fleet-sanctions/gur-masters/collection.json) | [GUR War & Sanctions: ship masters (dob and tin dropped)](https://war-sanctions.gur.gov.ua) | other | `rights-reserved` | 545 | [README](https://github.com/portolan-mirrors/osint-catalog/blob/main/catalog/shadow-fleet-sanctions/gur-masters/README.md) · [agent guide](https://github.com/portolan-mirrors/osint-catalog/blob/main/catalog/shadow-fleet-sanctions/gur-masters/AGENTS.md) |
| [OFAC SDN list: vessels and aircraft](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/osint-catalog/shadow-fleet-sanctions/ofac-sdn-vessels-aircraft/collection.json) | [OFAC SDN and Consolidated lists: vessels and aircraft](https://sanctionslist.ofac.treas.gov/) | [US Government work (17 U.S.C. 105)](https://www.usa.gov/government-copyright) | `open` | 1,906 | [README](https://github.com/portolan-mirrors/osint-catalog/blob/main/catalog/shadow-fleet-sanctions/ofac-sdn-vessels-aircraft/README.md) · [agent guide](https://github.com/portolan-mirrors/osint-catalog/blob/main/catalog/shadow-fleet-sanctions/ofac-sdn-vessels-aircraft/AGENTS.md) |
| [UK Sanctions List: ships](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/osint-catalog/shadow-fleet-sanctions/uk-sanctions-list/collection.json) | [UK Sanctions List (FCDO): designated ships and entities](https://www.gov.uk/government/publications/the-uk-sanctions-list) | [Open Government Licence v3.0](https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/) | `open` | 694 | [README](https://github.com/portolan-mirrors/osint-catalog/blob/main/catalog/shadow-fleet-sanctions/uk-sanctions-list/README.md) · [agent guide](https://github.com/portolan-mirrors/osint-catalog/blob/main/catalog/shadow-fleet-sanctions/uk-sanctions-list/AGENTS.md) |

### [Damage assessments](damage-assessments/README.md)

| Collection | Source | License | Class | Rows | Docs |
|---|---|---|---|---:|---|
| [UNOSAT damage assessment: Gaza Strip](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/osint-catalog/damage-assessments/unosat-gaza-damage/collection.json) | [UNOSAT damage assessments: Gaza Strip](https://data.humdata.org/organization/unosat) | [CC BY-SA (as the source HDX datasets state it, no version)](https://opendefinition.org/licenses/cc-by-sa/) | `share-alike` | 804,562 | [README](https://github.com/portolan-mirrors/osint-catalog/blob/main/catalog/damage-assessments/unosat-gaza-damage/README.md) · [agent guide](https://github.com/portolan-mirrors/osint-catalog/blob/main/catalog/damage-assessments/unosat-gaza-damage/AGENTS.md) |
| [UNOSAT damage assessment: Ukraine](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/osint-catalog/damage-assessments/unosat-ukraine-damage/collection.json) | [UNOSAT damage assessments: Ukraine](https://data.humdata.org/organization/unosat) | [CC BY-SA (as the source HDX datasets state it, no version)](https://opendefinition.org/licenses/cc-by-sa/) | `share-alike` | 15,754 | [README](https://github.com/portolan-mirrors/osint-catalog/blob/main/catalog/damage-assessments/unosat-ukraine-damage/README.md) · [agent guide](https://github.com/portolan-mirrors/osint-catalog/blob/main/catalog/damage-assessments/unosat-ukraine-damage/AGENTS.md) |

### [OSINT investigations](investigations/README.md)

| Collection | Source | License | Class | Rows | Docs |
|---|---|---|---|---:|---|
| [Bellingcat: civilian harm in Ukraine](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/osint-catalog/investigations/bellingcat-ukraine-civilian-harm/collection.json) | [Bellingcat: Civilian Harm in Ukraine (TimeMap)](https://ukraine.bellingcat.com/) | other | `rights-reserved` | 2,517 | [README](https://github.com/portolan-mirrors/osint-catalog/blob/main/catalog/investigations/bellingcat-ukraine-civilian-harm/README.md) · [agent guide](https://github.com/portolan-mirrors/osint-catalog/blob/main/catalog/investigations/bellingcat-ukraine-civilian-harm/AGENTS.md) |

### [Frontlines](frontlines/README.md)

| Collection | Source | License | Class | Rows | Docs |
|---|---|---|---|---:|---|
| [DeepStateMap: occupied territory and frontline (link-only)](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/osint-catalog/frontlines/deepstatemap/collection.json) | [DeepStateMap occupied territory and frontline](https://deepstatemap.live/) | [DeepStateMap terms of use (no redistribution without written consent)](https://deepstatemap.live/license-en.html) | `link-only` | — | [README](https://github.com/portolan-mirrors/osint-catalog/blob/main/catalog/frontlines/deepstatemap/README.md) · [agent guide](https://github.com/portolan-mirrors/osint-catalog/blob/main/catalog/frontlines/deepstatemap/AGENTS.md) |
| [ISW/CTP assessed control of terrain in Ukraine (link-only)](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/osint-catalog/frontlines/isw-control-of-terrain/collection.json) | [ISW/CTP assessed control of terrain in Ukraine](https://www.understandingwar.org/) | [ISW ArcGIS item license statement (no use without written consent)](https://www.arcgis.com/home/item.html?id=9f04944a2fe84edab9da31750c2b15eb) | `link-only` | — | [README](https://github.com/portolan-mirrors/osint-catalog/blob/main/catalog/frontlines/isw-control-of-terrain/README.md) · [agent guide](https://github.com/portolan-mirrors/osint-catalog/blob/main/catalog/frontlines/isw-control-of-terrain/AGENTS.md) |

### [Conflict signals](signals/README.md)

| Collection | Source | License | Class | Rows | Docs |
|---|---|---|---|---:|---|
| *none built yet* | — | — | — | — | — |

### [Reference layers](reference/README.md)

| Collection | Source | License | Class | Rows | Docs |
|---|---|---|---|---:|---|
| *none built yet* | — | — | — | — | — |

## Licenses

There is no single license. A collection's own terms govern its use, and combining
collections combines their obligations. Every built collection states its license in
`license`, in its README, in a `rel: license` link, and as a `license:<class>` keyword:

| Keyword | What it means |
|---|---|
| `license:open` | Public domain, CC0, CC BY or OGL. GDELT's own terms count as open too. Use it for anything, with attribution where the producer asks for it. |
| `license:share-alike` | ODbL or CC BY-SA. Attribution, and a derived database must be released under the same terms. |
| `license:noncommercial` | Any non-commercial term. Not usable in a commercial product. |
| `license:rights-reserved` | The producer has granted no license. This catalog hosts the data anyway, for research, journalism and sanctions-compliance use, with the producer's attribution and a takedown contact. All rights remain with the producer. |
| `license:link-only` | The producer's terms forbid redistribution, so no data is mirrored here. The collection holds the metadata and links to the producer's own download. |

A `link-only` collection carries no data at all: it holds the metadata, a link to the
producer's own page, and a link to the open alternative in this catalog, if there is one.
An entry not yet built still carries its `license_class` in the registry, so the table
below lists every planned collection, not only what exists today.

| Collection | Group | License | Class |
|---|---|---|---|
| `all-conflict-events` (not yet built; [registry entry](https://github.com/portolan-mirrors/osint-catalog/blob/main/tools/sources.d/_featured.json)) | — (root) | — | `share-alike` |
| [UCDP Georeferenced Event Dataset (GED)](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/osint-catalog/conflict-events/ucdp-ged/collection.json) | Conflict events | [license](https://creativecommons.org/licenses/by/4.0/) | `open` |
| [UCDP Candidate Events Dataset](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/osint-catalog/conflict-events/ucdp-candidate/collection.json) | Conflict events | [license](https://creativecommons.org/licenses/by/4.0/) | `open` |
| `conflict-events/ucdp-violent-political-protest` (not yet built; [registry entry](https://github.com/portolan-mirrors/osint-catalog/blob/main/tools/sources.d/conflict-events.json)) | Conflict events | CC-BY-4.0 | `open` |
| `conflict-events/polecat` (not yet built; [registry entry](https://github.com/portolan-mirrors/osint-catalog/blob/main/tools/sources.d/conflict-events.json)) | Conflict events | CC0-1.0, but see license_note: the record's own notesText restricts use | `noncommercial` |
| `conflict-events/crowd-counting-consortium` (not yet built; [registry entry](https://github.com/portolan-mirrors/osint-catalog/blob/main/tools/sources.d/conflict-events.json)) | Conflict events | CC0-1.0 | `open` |
| `conflict-events/priogrid-cells` (not yet built; [registry entry](https://github.com/portolan-mirrors/osint-catalog/blob/main/tools/sources.d/conflict-events.json)) | Conflict events | ODC-By-1.0 | `open` |
| `conflict-events/views-forecasts` (not yet built; [registry entry](https://github.com/portolan-mirrors/osint-catalog/blob/main/tools/sources.d/conflict-events.json)) | Conflict events | CC-BY-SA-4.0 | `share-alike` |
| [UNOSAT damage assessment: Gaza Strip](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/osint-catalog/damage-assessments/unosat-gaza-damage/collection.json) | Damage assessments | [CC BY-SA (as the source HDX datasets state it, no version)](https://opendefinition.org/licenses/cc-by-sa/) | `share-alike` |
| [UNOSAT damage assessment: Ukraine](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/osint-catalog/damage-assessments/unosat-ukraine-damage/collection.json) | Damage assessments | [CC BY-SA (as the source HDX datasets state it, no version)](https://opendefinition.org/licenses/cc-by-sa/) | `share-alike` |
| `damage-assessments/unosat-sudan-damage` (not yet built; [registry entry](https://github.com/portolan-mirrors/osint-catalog/blob/main/tools/sources.d/damage-assessments.json)) | Damage assessments | other | `share-alike` |
| `damage-assessments/unosat-syria-damage` (not yet built; [registry entry](https://github.com/portolan-mirrors/osint-catalog/blob/main/tools/sources.d/damage-assessments.json)) | Damage assessments | other | `share-alike` |
| `damage-assessments/copernicus-ems-conflict` (not yet built; [registry entry](https://github.com/portolan-mirrors/osint-catalog/blob/main/tools/sources.d/damage-assessments.json)) | Damage assessments | other | `open` |
| [DeepStateMap: occupied territory and frontline (link-only)](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/osint-catalog/frontlines/deepstatemap/collection.json) | Frontlines | [DeepStateMap terms of use (no redistribution without written consent)](https://deepstatemap.live/license-en.html) | `link-only` |
| [ISW/CTP assessed control of terrain in Ukraine (link-only)](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/osint-catalog/frontlines/isw-control-of-terrain/collection.json) | Frontlines | [ISW ArcGIS item license statement (no use without written consent)](https://www.arcgis.com/home/item.html?id=9f04944a2fe84edab9da31750c2b15eb) | `link-only` |
| `gdelt/gdelt-events` (not yet built; [registry entry](https://github.com/portolan-mirrors/osint-catalog/blob/main/tools/sources.d/gdelt.json)) | GDELT event archive | [GDELT terms of use](https://www.gdeltproject.org/about.html) | `open` |
| `gdelt/gdelt-conflict-events` (not yet built; [registry entry](https://github.com/portolan-mirrors/osint-catalog/blob/main/tools/sources.d/gdelt.json)) | GDELT event archive | [GDELT terms of use](https://www.gdeltproject.org/about.html) | `open` |
| `gdelt/gdelt-event-grid` (not yet built; [registry entry](https://github.com/portolan-mirrors/osint-catalog/blob/main/tools/sources.d/gdelt.json)) | GDELT event archive | [GDELT terms of use](https://www.gdeltproject.org/about.html) | `open` |
| `gdelt/gdelt-mentions` (not yet built; [registry entry](https://github.com/portolan-mirrors/osint-catalog/blob/main/tools/sources.d/gdelt.json)) | GDELT event archive | [GDELT terms of use](https://www.gdeltproject.org/about.html) | `open` |
| `gdelt/gdelt-gkg-conflict` (not yet built; [registry entry](https://github.com/portolan-mirrors/osint-catalog/blob/main/tools/sources.d/gdelt.json)) | GDELT event archive | [GDELT terms of use](https://www.gdeltproject.org/about.html) | `open` |
| `gdelt/gdelt-gkg-locations` (not yet built; [registry entry](https://github.com/portolan-mirrors/osint-catalog/blob/main/tools/sources.d/gdelt.json)) | GDELT event archive | [GDELT terms of use](https://www.gdeltproject.org/about.html) | `open` |
| `gdelt/gdelt-gkg` (not yet built; [registry entry](https://github.com/portolan-mirrors/osint-catalog/blob/main/tools/sources.d/gdelt.json)) | GDELT event archive | [GDELT terms of use](https://www.gdeltproject.org/about.html) | `open` |
| [Bellingcat: civilian harm in Ukraine](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/osint-catalog/investigations/bellingcat-ukraine-civilian-harm/collection.json) | OSINT investigations | other | `rights-reserved` |
| `investigations/cir-sudan-witness` (not yet built; [registry entry](https://github.com/portolan-mirrors/osint-catalog/blob/main/tools/sources.d/investigations.json)) | OSINT investigations | other | `rights-reserved` |
| `investigations/geoconfirmed` (not yet built; [registry entry](https://github.com/portolan-mirrors/osint-catalog/blob/main/tools/sources.d/investigations.json)) | OSINT investigations | other | `rights-reserved` |
| `investigations/icij-offshore-leaks` (not yet built; [registry entry](https://github.com/portolan-mirrors/osint-catalog/blob/main/tools/sources.d/investigations.json)) | OSINT investigations | ODbL-1.0 | `share-alike` |
| `reference/ref-fieldmaps-admin` (not yet built; [registry entry](https://github.com/portolan-mirrors/osint-catalog/blob/main/tools/sources.d/reference.json)) | Reference layers | other | `open` |
| `reference/ref-ghsl-population` (not yet built; [registry entry](https://github.com/portolan-mirrors/osint-catalog/blob/main/tools/sources.d/reference.json)) | Reference layers | other | `open` |
| `reference/ref-worldpop-h3` (not yet built; [registry entry](https://github.com/portolan-mirrors/osint-catalog/blob/main/tools/sources.d/reference.json)) | Reference layers | other | `open` |
| `reference/ref-gem-energy` (not yet built; [registry entry](https://github.com/portolan-mirrors/osint-catalog/blob/main/tools/sources.d/reference.json)) | Reference layers | other | `open` |
| `reference/ref-overture` (not yet built; [registry entry](https://github.com/portolan-mirrors/osint-catalog/blob/main/tools/sources.d/reference.json)) | Reference layers | other | `open` |
| `reference/ref-unosat` (not yet built; [registry entry](https://github.com/portolan-mirrors/osint-catalog/blob/main/tools/sources.d/reference.json)) | Reference layers | other | `open` |
| `reference/ref-firms` (not yet built; [registry entry](https://github.com/portolan-mirrors/osint-catalog/blob/main/tools/sources.d/reference.json)) | Reference layers | other | `open` |
| `reference/ref-maritime` (not yet built; [registry entry](https://github.com/portolan-mirrors/osint-catalog/blob/main/tools/sources.d/reference.json)) | Reference layers | other | `open` |
| [GUR shadow fleet: vessels](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/osint-catalog/shadow-fleet-sanctions/gur-vessels/collection.json) | Shadow fleet and sanctions | other | `rights-reserved` |
| [GUR shadow fleet: ports visited](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/osint-catalog/shadow-fleet-sanctions/gur-ports/collection.json) | Shadow fleet and sanctions | other | `rights-reserved` |
| [GUR shadow fleet: port visits](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/osint-catalog/shadow-fleet-sanctions/gur-port-visits/collection.json) | Shadow fleet and sanctions | other | `rights-reserved` |
| [GUR shadow fleet: owners, managers and operators](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/osint-catalog/shadow-fleet-sanctions/gur-companies/collection.json) | Shadow fleet and sanctions | other | `rights-reserved` |
| [GUR shadow fleet: ship masters](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/osint-catalog/shadow-fleet-sanctions/gur-masters/collection.json) | Shadow fleet and sanctions | other | `rights-reserved` |
| [OFAC SDN list: vessels and aircraft](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/osint-catalog/shadow-fleet-sanctions/ofac-sdn-vessels-aircraft/collection.json) | Shadow fleet and sanctions | [US Government work (17 U.S.C. 105)](https://www.usa.gov/government-copyright) | `open` |
| [UK Sanctions List: ships](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/osint-catalog/shadow-fleet-sanctions/uk-sanctions-list/collection.json) | Shadow fleet and sanctions | [Open Government Licence v3.0](https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/) | `open` |
| `shadow-fleet-sanctions/sanctioned-vessels` (not yet built; [registry entry](https://github.com/portolan-mirrors/osint-catalog/blob/main/tools/sources.d/shadow-fleet-sanctions.json)) | Shadow fleet and sanctions | other | `rights-reserved` |
| `shadow-fleet-sanctions/gur-aircraft` (not yet built; [registry entry](https://github.com/portolan-mirrors/osint-catalog/blob/main/tools/sources.d/shadow-fleet-sanctions.json)) | Shadow fleet and sanctions | other | `rights-reserved` |
| `shadow-fleet-sanctions/gur-weapon-components` (not yet built; [registry entry](https://github.com/portolan-mirrors/osint-catalog/blob/main/tools/sources.d/shadow-fleet-sanctions.json)) | Shadow fleet and sanctions | other | `rights-reserved` |
| `shadow-fleet-sanctions/gur-unmanned-systems` (not yet built; [registry entry](https://github.com/portolan-mirrors/osint-catalog/blob/main/tools/sources.d/shadow-fleet-sanctions.json)) | Shadow fleet and sanctions | other | `rights-reserved` |
| `shadow-fleet-sanctions/gur-rostec` (not yet built; [registry entry](https://github.com/portolan-mirrors/osint-catalog/blob/main/tools/sources.d/shadow-fleet-sanctions.json)) | Shadow fleet and sanctions | other | `rights-reserved` |
| `signals/firms-conflict-fires` (not yet built; [registry entry](https://github.com/portolan-mirrors/osint-catalog/blob/main/tools/sources.d/signals.json)) | Conflict signals | [CC0 1.0 Universal](https://creativecommons.org/publicdomain/zero/1.0/) | `open` |
| `signals/ukraine-air-raid-alerts` (not yet built; [registry entry](https://github.com/portolan-mirrors/osint-catalog/blob/main/tools/sources.d/signals.json)) | Conflict signals | MIT | `open` |

## Collection modes

Every collection has a mode, stated in the registry and carried on its built
`collection.json` as `osint:mode`. Only `mirror` and `slice` carry data assets
(`osintcommon.has_data`); `reference` and `link-only` are metadata and links only.

| Mode | What it means |
|---|---|
| `mirror` | This catalog downloads the producer's data, converts it and hosts it. |
| `slice` | The upstream data already exists as a Portolan catalog. This catalog hosts a filtered subset, with OSINT-specific columns, styles and docs, and links back to the upstream collection. |
| `reference` | No data here. The collection points at the upstream Portolan collection and gives a tested DuckDB recipe that joins it to this catalog's collections. |
| `link-only` | No data here, because the producer's terms forbid mirroring. The collection holds metadata and a link to the producer's own download. |

Of the 48 collections this catalog's registry currently plans: `mirror` (32), `slice` (5), `reference` (8), `link-only` (3).
## Sources assessed

Every open source considered for this catalog, and what was decided. The research
behind each verdict, with citations, is in
[docs/research](https://github.com/portolan-mirrors/osint-catalog/tree/main/docs/research) in the source repository.

| Source | Verdict | Reason |
|---|---|---|
| [ACLED](https://acleddata.com/eula) | rejected | EULA §3.1: only transformative non-commercial outputs that cannot be reverse-engineered; no functional substitute. |
| [Global Terrorism Database](https://www.start.umd.edu/gtd-terms) | rejected | Revocable non-transferable license; commercial use needs an agreement. |
| [Airwars](https://github.com/Airwars-org/codebook) | rejected | Data by email request only. |
| [ICEWS](https://dataverse.harvard.edu/dataset.xhtml?persistentId=doi:10.7910/DVN/28075) | not planned | Discontinued April 2023; superseded by POLECAT. |
| [Mass Mobilization](https://dataverse.harvard.edu/dataverse/MMdata) | not planned | No coordinates; ends 2020. |
| [SCAD](https://www.strausscenter.org/ccaps-research-areas/social-conflict/database/) | not planned | No license; stalled 2017. |
| [OpenSanctions](https://www.opensanctions.org/licensing/) | rejected | CC BY-NC 4.0; use the primary lists. |
| [KSE Institute shadow fleet tracker](https://sanctions.kse.ua/) | rejected | PDF only; Kpler and Equasis inputs. |
| [EU Financial Sanctions Files](https://data.europa.eu/) | not planned | No vessels in the FSF; persons and entities only. |
| [GPSJam](https://gpsjam.org/) | rejected | No license; ADS-B Exchange upstream restricted. |

## Attribution

Each built collection names its producer in `providers` and states how it asks to be
cited. No producer endorses this catalog.

Catalog metadata, styles and tooling: Apache-2.0, maintained in
[github.com/portolan-mirrors/osint-catalog](https://github.com/portolan-mirrors/osint-catalog). Report a problem with the mirror in the
[issue tracker](https://github.com/portolan-mirrors/osint-catalog/issues); report a problem with a record to its producer, as
each collection's README explains.
