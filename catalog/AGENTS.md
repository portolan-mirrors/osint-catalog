# AGENTS.md — OSINT catalog

Guidance for AI agents and automated clients. Each collection's own `AGENTS.md`
has the column-level detail, join keys and tested queries; read it before querying
that collection.

Root: `https://data.source.coop/portolan-mirrors/osint-catalog/catalog.json`

## Shape

One subcatalog per theme (`conflict-events`, `gdelt`, `shadow-fleet-sanctions`, `damage-assessments`, `investigations`, `signals`, `reference`), and every
collection under its theme, except the featured entry point, which has no group and
sits at the catalog root. A collection id is its path from the root, for example
`all-conflict-events`.

| id | Collection | License | Class | Mode | Rows | Data file |
|---|---|---|---|---|---:|---|
| `all-conflict-events` | All Conflict Events | other | `open` | `mirror` | 952,348 | `https://data.source.coop/portolan-mirrors/osint-catalog/all-conflict-events/all-conflict-events.parquet` |
| `conflict-events/ucdp-ged` | UCDP Georeferenced Event Dataset (GED) | CC-BY-4.0 | `open` | `mirror` | 417,968 | `https://data.source.coop/portolan-mirrors/osint-catalog/conflict-events/ucdp-ged/ucdp-ged.parquet` |
| `conflict-events/ucdp-candidate` | UCDP Candidate Events Dataset | CC-BY-4.0 | `open` | `mirror` | 2,418 | `https://data.source.coop/portolan-mirrors/osint-catalog/conflict-events/ucdp-candidate/ucdp-candidate.parquet` |
| `conflict-events/ucdp-violent-political-protest` | UCDP Violent Political Protest (VPP) GED | CC-BY-4.0 | `open` | `mirror` | 1,429 | `https://data.source.coop/portolan-mirrors/osint-catalog/conflict-events/ucdp-violent-political-protest/ucdp-violent-political-protest.parquet` |
| `conflict-events/crowd-counting-consortium` | Crowd Counting Consortium (CCC) U.S. protest events | CC0-1.0 | `open` | `mirror` | 63,147 | `https://data.source.coop/portolan-mirrors/osint-catalog/conflict-events/crowd-counting-consortium/crowd-counting-consortium.parquet` |
| `conflict-events/priogrid-cells` | PRIO-GRID cells | ODC-By-1.0 | `open` | `mirror` | 259,200 | `https://data.source.coop/portolan-mirrors/osint-catalog/conflict-events/priogrid-cells/priogrid-cells.parquet` |
| `conflict-events/views-forecasts` | VIEWS fatality forecasts on PRIO-GRID | CC-BY-SA-4.0 | `share-alike` | `mirror` | 471,960 | `https://data.source.coop/portolan-mirrors/osint-catalog/conflict-events/views-forecasts/views-forecasts.parquet` |
| `gdelt/gdelt-conflict-events` | GDELT: conflict and political-violence events (CAMEO slice) | other | `open` | `mirror` | 468,815 | `https://data.source.coop/portolan-mirrors/osint-catalog/gdelt/gdelt-conflict-events/gdelt-conflict-events.parquet` |
| `shadow-fleet-sanctions/gur-vessels` | GUR shadow fleet: vessels | other | `rights-reserved` | `mirror` | 1,488 | `https://data.source.coop/portolan-mirrors/osint-catalog/shadow-fleet-sanctions/gur-vessels/gur-vessels.parquet` |
| `shadow-fleet-sanctions/gur-ports` | GUR shadow fleet: ports visited | other | `rights-reserved` | `mirror` | 1,286 | `https://data.source.coop/portolan-mirrors/osint-catalog/shadow-fleet-sanctions/gur-ports/gur-ports.parquet` |
| `shadow-fleet-sanctions/gur-port-visits` | GUR shadow fleet: port visits | other | `rights-reserved` | `mirror` | 20,987 | `https://data.source.coop/portolan-mirrors/osint-catalog/shadow-fleet-sanctions/gur-port-visits/gur-port-visits.parquet` |
| `shadow-fleet-sanctions/gur-companies` | GUR shadow fleet: owners, managers and operators | other | `rights-reserved` | `mirror` | 1,529 | `https://data.source.coop/portolan-mirrors/osint-catalog/shadow-fleet-sanctions/gur-companies/gur-companies.parquet` |
| `shadow-fleet-sanctions/gur-masters` | GUR shadow fleet: ship masters | other | `rights-reserved` | `mirror` | 545 | `https://data.source.coop/portolan-mirrors/osint-catalog/shadow-fleet-sanctions/gur-masters/gur-masters.parquet` |
| `shadow-fleet-sanctions/ofac-sdn-vessels-aircraft` | OFAC SDN list: vessels and aircraft | other | `open` | `mirror` | 1,906 | `https://data.source.coop/portolan-mirrors/osint-catalog/shadow-fleet-sanctions/ofac-sdn-vessels-aircraft/ofac-sdn-vessels-aircraft.parquet` |
| `shadow-fleet-sanctions/uk-sanctions-list` | UK Sanctions List: ships | OGL-UK-3.0 | `open` | `mirror` | 694 | `https://data.source.coop/portolan-mirrors/osint-catalog/shadow-fleet-sanctions/uk-sanctions-list/uk-sanctions-list.parquet` |
| `shadow-fleet-sanctions/sanctioned-vessels` | Sanctioned vessels: which lists name this ship? | other | `rights-reserved` | `mirror` | 2,377 | `https://data.source.coop/portolan-mirrors/osint-catalog/shadow-fleet-sanctions/sanctioned-vessels/sanctioned-vessels.parquet` |
| `shadow-fleet-sanctions/gur-weapon-components` | GUR: enterprises supplying foreign weapon components | other | `rights-reserved` | `mirror` | 685 | `https://data.source.coop/portolan-mirrors/osint-catalog/shadow-fleet-sanctions/gur-weapon-components/gur-weapon-components.parquet` |
| `shadow-fleet-sanctions/gur-unmanned-systems` | GUR: Russian UAV manufacturers | other | `rights-reserved` | `mirror` | 179 | `https://data.source.coop/portolan-mirrors/osint-catalog/shadow-fleet-sanctions/gur-unmanned-systems/gur-unmanned-systems.parquet` |
| `shadow-fleet-sanctions/gur-rostec` | GUR: Rostec-linked entities | other | `rights-reserved` | `mirror` | 836 | `https://data.source.coop/portolan-mirrors/osint-catalog/shadow-fleet-sanctions/gur-rostec/gur-rostec.parquet` |
| `damage-assessments/unosat-gaza-damage` | UNOSAT damage assessment: Gaza Strip | other | `share-alike` | `slice` | 804,562 | `https://data.source.coop/portolan-mirrors/osint-catalog/damage-assessments/unosat-gaza-damage/unosat-gaza-damage.parquet` |
| `damage-assessments/unosat-ukraine-damage` | UNOSAT damage assessment: Ukraine | other | `share-alike` | `slice` | 15,754 | `https://data.source.coop/portolan-mirrors/osint-catalog/damage-assessments/unosat-ukraine-damage/unosat-ukraine-damage.parquet` |
| `damage-assessments/unosat-sudan-damage` | UNOSAT damage assessment: Sudan | other | `share-alike` | `slice` | 23,646 | `https://data.source.coop/portolan-mirrors/osint-catalog/damage-assessments/unosat-sudan-damage/unosat-sudan-damage.parquet` |
| `damage-assessments/unosat-syria-damage` | UNOSAT damage assessment: Syria | other | `share-alike` | `slice` | 315,025 | `https://data.source.coop/portolan-mirrors/osint-catalog/damage-assessments/unosat-syria-damage/unosat-syria-damage.parquet` |
| `damage-assessments/copernicus-ems-conflict` | Copernicus EMS damage grading: conflict activations | other | `open` | `mirror` | 46,160 | `https://data.source.coop/portolan-mirrors/osint-catalog/damage-assessments/copernicus-ems-conflict/copernicus-ems-conflict.parquet` |
| `investigations/bellingcat-ukraine-civilian-harm` | Bellingcat: civilian harm in Ukraine | other | `rights-reserved` | `mirror` | 2,517 | `https://data.source.coop/portolan-mirrors/osint-catalog/investigations/bellingcat-ukraine-civilian-harm/bellingcat-ukraine-civilian-harm.parquet` |
| `investigations/cir-sudan-witness` | CIR Sudan Witness incidents | other | `rights-reserved` | `mirror` | 2,162 | `https://data.source.coop/portolan-mirrors/osint-catalog/investigations/cir-sudan-witness/cir-sudan-witness.parquet` |
| `investigations/icij-offshore-leaks` | ICIJ Offshore Leaks: entities | ODbL-1.0 | `share-alike` | `mirror` | 814,344 | `https://data.source.coop/portolan-mirrors/osint-catalog/investigations/icij-offshore-leaks/icij-offshore-leaks.parquet` |
| `signals/firms-conflict-fires` | FIRMS conflict-zone fire detections (VIIRS slice) | CC0-1.0 | `open` | `slice` | 127,209 | `https://data.source.coop/portolan-mirrors/osint-catalog/signals/firms-conflict-fires/firms-conflict-fires.parquet` |
| `signals/ukraine-air-raid-alerts` | Ukraine air-raid alerts, by oblast | MIT | `open` | `mirror` | 25 | `https://data.source.coop/portolan-mirrors/osint-catalog/signals/ukraine-air-raid-alerts/ukraine-air-raid-alerts.parquet` |
| `reference/ref-fieldmaps-admin` | Reference: FieldMaps Ukraine (UKR) admin boundaries (ADM1) | ODbL-1.0 | `share-alike` | `reference` | — | none (`reference`) |
| `reference/ref-ghsl-population` | Reference: GHSL population 2025 (100 m, Mollweide) | CC-BY-4.0 | `open` | `reference` | — | none (`reference`) |
| `reference/ref-worldpop-h3` | Reference: WorldPop 2025 on H3 (WorldPop R2025A) | CC-BY-4.0 | `open` | `reference` | — | none (`reference`) |
| `reference/ref-gem-energy` | Reference: Global Energy Monitor LNG terminals | CC-BY-4.0 | `open` | `reference` | — | none (`reference`) |
| `reference/ref-overture` | Reference: Overture Maps divisions (place names and centroids) | ODbL-1.0 | `share-alike` | `reference` | — | none (`reference`) |
| `reference/ref-unosat` | Reference: UNOSAT Rapid Mapping Archive, combined damage sites | other | `share-alike` | `reference` | — | none (`reference`) |
| `reference/ref-firms` | Reference: NASA FIRMS all-time fire detection count (A5 grid) | CC0-1.0 | `open` | `reference` | — | none (`reference`) |
| `reference/ref-maritime` | Reference: UN/LOCODE port locations (maritime-data-catalog) | other | `share-alike` | `reference` | — | none (`reference`) |

## How to read it

GeoParquet 2.0, CRS84 (longitude, latitude), native `geometry` plus a `bbox`
covering struct for 1.x readers, Hilbert-sorted, zstd. DuckDB reads it in
place over HTTP range requests:

```sql
SELECT *
FROM read_parquet('https://data.source.coop/portolan-mirrors/osint-catalog/all-conflict-events/all-conflict-events.parquet')
LIMIT 10;
```

The example reads whichever collection is built first, so it selects every
column rather than naming one. A collection's own AGENTS.md carries queries
written against its real columns.

The PMTiles files are for maps and carry a subset of columns; query the GeoParquet.
A raster asset is a Cloud-Optimized GeoTIFF: read it with GDAL or `ST_Read` and the
spatial extension, not with `read_parquet`. A `reference` or `link-only` collection
has no file to query at all; follow its `related`/`via` or `source` link instead.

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
