# AGENTS.md — OSINT catalog

Guidance for AI agents and automated clients. Each collection's own `AGENTS.md`
has the column-level detail, join keys and tested queries; read it before querying
that collection.

Root: `https://data.source.coop/portolan-mirrors/osint-catalog/catalog.json`

## Shape

One subcatalog per theme (`conflict-events`, `gdelt`, `shadow-fleet-sanctions`, `damage-assessments`, `investigations`, `frontlines`, `signals`, `reference`), and every
collection under its theme, except the featured entry point, which has no group and
sits at the catalog root. A collection id is its path from the root, for example
`all-conflict-events`.

| id | Collection | License | Class | Mode | Rows | Data file |
|---|---|---|---|---|---:|---|
| *none built yet* | — | — | — | — | — | — |

## How to read it

No queryable collection is built yet.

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
