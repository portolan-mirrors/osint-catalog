# AGENTS.md — OSINT catalog

Guidance for AI agents and automated clients. Each collection's own `AGENTS.md`
has the column-level detail, join keys and tested queries; read it before querying
that collection.

Root: `https://data.source.coop/portolan-mirrors/osint-catalog/catalog.json`

## Shape

One subcatalog per theme (`conflict-events`, `gdelt`, `shadow-fleet-sanctions`, `damage-assessments`, `investigations`, `frontlines`, `signals`, `reference`), and every
collection under its theme, except the featured entry point, which has no group and
sits at the catalog root. A collection id is its path from the root, for example
`conflict-events/ucdp-ged`.

| id | Collection | License | Class | Mode | Rows | Data file |
|---|---|---|---|---|---:|---|
| `conflict-events/ucdp-ged` | UCDP Georeferenced Event Dataset (GED) | CC-BY-4.0 | `open` | `mirror` | 417,968 | `https://data.source.coop/portolan-mirrors/osint-catalog/conflict-events/ucdp-ged/ucdp-ged.parquet` |
| `conflict-events/ucdp-candidate` | UCDP Candidate Events Dataset | CC-BY-4.0 | `open` | `mirror` | 2,418 | `https://data.source.coop/portolan-mirrors/osint-catalog/conflict-events/ucdp-candidate/ucdp-candidate.parquet` |
| `shadow-fleet-sanctions/gur-vessels` | GUR shadow fleet: vessels | other | `rights-reserved` | `mirror` | 1,488 | `https://data.source.coop/portolan-mirrors/osint-catalog/shadow-fleet-sanctions/gur-vessels/gur-vessels.parquet` |
| `shadow-fleet-sanctions/gur-ports` | GUR shadow fleet: ports visited | other | `rights-reserved` | `mirror` | 1,286 | `https://data.source.coop/portolan-mirrors/osint-catalog/shadow-fleet-sanctions/gur-ports/gur-ports.parquet` |
| `shadow-fleet-sanctions/gur-port-visits` | GUR shadow fleet: port visits | other | `rights-reserved` | `mirror` | 20,987 | `https://data.source.coop/portolan-mirrors/osint-catalog/shadow-fleet-sanctions/gur-port-visits/gur-port-visits.parquet` |
| `shadow-fleet-sanctions/gur-companies` | GUR shadow fleet: owners, managers and operators | other | `rights-reserved` | `mirror` | 1,529 | `https://data.source.coop/portolan-mirrors/osint-catalog/shadow-fleet-sanctions/gur-companies/gur-companies.parquet` |
| `shadow-fleet-sanctions/gur-masters` | GUR shadow fleet: ship masters | other | `rights-reserved` | `mirror` | 545 | `https://data.source.coop/portolan-mirrors/osint-catalog/shadow-fleet-sanctions/gur-masters/gur-masters.parquet` |
| `shadow-fleet-sanctions/ofac-sdn-vessels-aircraft` | OFAC SDN list: vessels and aircraft | other | `open` | `mirror` | 1,906 | `https://data.source.coop/portolan-mirrors/osint-catalog/shadow-fleet-sanctions/ofac-sdn-vessels-aircraft/ofac-sdn-vessels-aircraft.parquet` |
| `shadow-fleet-sanctions/uk-sanctions-list` | UK Sanctions List: ships | OGL-UK-3.0 | `open` | `mirror` | 694 | `https://data.source.coop/portolan-mirrors/osint-catalog/shadow-fleet-sanctions/uk-sanctions-list/uk-sanctions-list.parquet` |
| `damage-assessments/unosat-gaza-damage` | UNOSAT damage assessment: Gaza Strip | other | `share-alike` | `slice` | 804,562 | `https://data.source.coop/portolan-mirrors/osint-catalog/damage-assessments/unosat-gaza-damage/unosat-gaza-damage.parquet` |
| `damage-assessments/unosat-ukraine-damage` | UNOSAT damage assessment: Ukraine | other | `share-alike` | `slice` | 15,754 | `https://data.source.coop/portolan-mirrors/osint-catalog/damage-assessments/unosat-ukraine-damage/unosat-ukraine-damage.parquet` |
| `investigations/bellingcat-ukraine-civilian-harm` | Bellingcat: civilian harm in Ukraine | other | `rights-reserved` | `mirror` | 2,517 | `https://data.source.coop/portolan-mirrors/osint-catalog/investigations/bellingcat-ukraine-civilian-harm/bellingcat-ukraine-civilian-harm.parquet` |
| `frontlines/deepstatemap` | DeepStateMap: occupied territory and frontline (link-only) | other | `link-only` | `link-only` | — | none (`link-only`) |
| `frontlines/isw-control-of-terrain` | ISW/CTP assessed control of terrain in Ukraine (link-only) | other | `link-only` | `link-only` | — | none (`link-only`) |

## How to read it

GeoParquet 2.0, CRS84 (longitude, latitude), native `geometry` plus a `bbox`
covering struct for 1.x readers, Hilbert-sorted, zstd. DuckDB reads it in
place over HTTP range requests:

```sql
SELECT *
FROM read_parquet('https://data.source.coop/portolan-mirrors/osint-catalog/conflict-events/ucdp-ged/ucdp-ged.parquet')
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
