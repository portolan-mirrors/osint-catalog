# CIR Sudan Witness incidents

[Open in data browser](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/osint-catalog/investigations/cir-sudan-witness/collection.json) · [Source repository](https://github.com/portolan-mirrors/osint-catalog) · [Report a problem](https://github.com/portolan-mirrors/osint-catalog/issues) · [Hosting repository](https://source.coop/portolan-mirrors/osint-catalog)

**No license is granted.** All rights remain with Centre for Information Resilience (CIR). This catalog publishes the data for research, journalism and sanctions-compliance use, with the producer's attribution. The producer publishes no license and no terms of use for this data. See the producer's own page: https://sudanwitness.info-res.org/datasets. Takedown on request: [open an issue](https://github.com/portolan-mirrors/osint-catalog/issues).

## What a row is

One incident in or near Sudan that CIR recorded on its [Sudan Witness Data
Hub](https://sudanwitness.info-res.org/datasets), built from open-source
reporting (social media, local and international news) and satellite imagery,
and verified and geolocated by CIR's own analysts. A row is CIR's own record
of a reported incident, not an independent verification by this catalog.

## Coverage

| Measure | Value |
|---|---|
| Incidents | 2162 |
| With a position | 2162 |
| Date range (`verified_date`) | 2020-12-01 to 2026-10-28 |
| Distinct `entry_number` values | 2162 (0 repeat) |
| Recorded airstrikes | 279 |
| At latitude 0, longitude 0 | 0 |
| No description recorded | 0 |
| Countries recorded | 8 (almost all Sudan; Chad (6), Ethiopia (3), Saudi Arabia (1), Rwanda (1), Kenya (1), Egypt (1), Central African Republic (1) elsewhere) |

By `map_category`: Damage (1185), Conflict activity (656), Harm to persons (250), Other (71).

Every number above comes from a DuckDB query the builder runs over the
published Parquet. See AGENTS.md for the queries.

## Quirks

- **`description` is free text and may name individuals.** CIR wrote it to
  summarize the reported incident, and it can include the names of local
  officials, witnesses, or reported casualties. This catalog carries the
  field exactly as CIR published it. It does **not** parse, enrich, geocode,
  cross-reference or index this field, and it adds **no derived column**
  about any person it names, per this catalog's rule against columns that
  identify victims.
- **`forms_of_violence` and `harm_to_persons` are comma-joined text**, not
  structured lists, and a value can itself contain an ampersand or other
  punctuation (e.g. `Bombing Explosion & Gunfire`), so a naive split on comma
  is the right approach but the result is CIR's own free-text category
  names, not a fixed code list.
- **A few rows record a country other than Sudan** (Chad (6), Ethiopia (3), Saudi Arabia (1), Rwanda (1), Kenya (1), Egypt (1), Central African Republic (1)): CIR's
  Sudan coverage area extends slightly across the border where reported
  activity was near it.
- **`location_status` can carry more than one value**, comma-joined (a
  handful of rows read `Claimed/presumed,Geolocated` or
  `Geolocated,Defined area`), when CIR's own layer recorded both.
- **Positions are CIR's own geolocation**, not re-verified by this catalog.
  Every record in this build carries a latitude and a longitude, so
  `with_geom` equals the row count; 0 of them sit at
  latitude 0, longitude 0 as of this build.
- **This mirror covers the `SUW_Incidents` layer only.** CIR's Data Hub also
  publishes a separate `Fires_Sudan` fire-detection layer with its own,
  different schema. CIR's own service reported `1,351` points on that
  layer, confirmed live 2026-12-11. It is not
  included in this collection; a future collection could mirror it
  separately once a maintainer reviews its fields.

## What this must not be used for

Do not use this collection to target, locate or harass any person, whether
named in `description` or associated with a reported incident. Positions and
descriptions are as reported by CIR and have not been verified by this
catalog. This mirror exists for research, journalism and
sanctions-compliance use, consistent with the rights-reserved notice above.

## Licence

**No license is granted.** All rights remain with Centre for Information Resilience (CIR). This catalog publishes the data for research, journalism and sanctions-compliance use, with the producer's attribution. The producer publishes no license and no terms of use for this data. See the producer's own page: https://sudanwitness.info-res.org/datasets. Takedown on request: [open an issue](https://github.com/portolan-mirrors/osint-catalog/issues).

## Where to fix the data

An error in CIR's own reporting or geolocation belongs with CIR; this
catalog could not find a dataset-specific takedown contact (info-res.org
returns HTTP 403 to automated fetch tools, as of 2026-12-11). A conversion
error in this mirror belongs in [an issue](https://github.com/portolan-mirrors/osint-catalog/issues) on this
repository.

## Files

| Asset | File | Size |
|---|---|---|
| GeoParquet | [`cir-sudan-witness.parquet`](https://data.source.coop/portolan-mirrors/osint-catalog/investigations/cir-sudan-witness/cir-sudan-witness.parquet) | 0.2 MB |
| PMTiles | [`cir-sudan-witness.pmtiles`](https://data.source.coop/portolan-mirrors/osint-catalog/investigations/cir-sudan-witness/cir-sudan-witness.pmtiles) | 0.7 MB |

Row count: 2,162 (`table:row_count` in [collection.json](collection.json)).
Column meanings: `table:columns` in the same file, and the
[agent guide](AGENTS.md) for join keys, quirks and tested queries.

## Map styles

| Style | What it shows |
|---|---|
| Incident category (default) | Colour by CIR's own top-level category (`map_category`): Damage, Conflict activity, Harm to persons, Other. The default, because what kind of incident this is is the first question a reader asks. |
| Content-warning level | Colour by CIR's content-warning scale for the linked media, from 1 (None) to 6 (Extremely Graphic). Check this before following a `link`. |
| Airstrikes | Red where CIR recorded `airstrike` as true. |
| Evidence type | Colour by how CIR substantiated the record: verified open-source media, satellite imagery, or another type. |
| Every incident | One colour for every incident, for a backdrop under another layer. |

## Source and license

Producer: [Centre for Information Resilience (CIR)](https://www.info-res.org/).
Original source: [CIR Sudan Witness incidents](https://sudanwitness.info-res.org/datasets).
Original files:

- [SUW_Incidents WFS GetCapabilities (verified HTTP 200, 2026-12-11)](https://services-eu1.arcgis.com/06WOSMGHsCnaFyMp/arcgis/rest/services/SUW_Incidents/FeatureServer/WFSServer?service=wfs&request=getcapabilities)
- [SUW_Incidents ArcGIS FeatureServer layer 0 (incidents, point, `2,162` features, CIR, verified 2026-12-11)](https://services-eu1.arcgis.com/06WOSMGHsCnaFyMp/arcgis/rest/services/SUW_Incidents/FeatureServer/0)
- [Fires_Sudan ArcGIS FeatureServer layer 0 (fires, point, `1,351` features, CIR, verified 2026-12-11)](https://services-eu1.arcgis.com/06WOSMGHsCnaFyMp/arcgis/rest/services/Fires_Sudan/FeatureServer/0)
- [SUW_Incidents GeoJSON export (ArcGIS Hub async download job; verified HTTP 202 accepted, 2026-12-11)](https://sudanwitness.info-res.org/api/download/v1/items/a6ddabdbfd6c4bd582cc03efb6976608/geojson?layers=0)

Mirrored release: **see collection.json `updated`**.

The producer publishes no license and no terms of use for this data. See the producer's own page: https://sudanwitness.info-res.org/datasets. 

Attribution: *could not verify. No attribution wording is given on the datasets page or in the FeatureServer/DCAT metadata that could be read by automated means.*

Cite as: *CIR Sudan Witness incidents.*

Changes from the source: format conversion to GeoParquet 2.0 and PMTiles, snake_case column names and geometry built from the source coordinates. Columns marked *Derived.* are computed by this catalog; every other value is as published.
The producer does not endorse this mirror.
