# What the Portolan registry already holds

Checked on 2026-12-11 against the registry's collection index,
<https://registry.portolan-sdi.org/v0.1/collections.parquet>, which listed
21,448 entries from 122 catalogs. Re-check it before you build a new
mirror. When a dataset is already published as a Portolan catalog, build
a `slice` or a `reference` here. Do not mirror it again.

```sql
-- Find candidates in the registry (download the file first; it is ~25 MB)
SELECT "portolan_registry:id" AS catalog, id, title, license, href
FROM 'collections.parquet'
WHERE type = 'Collection'
  AND regexp_matches(lower(title || ' ' || coalesce(description, '')),
                     'damage|conflict|fire|boundar|population|port');
```

## Used as slices (this catalog hosts a filtered subset)

Re-verified 2026-12-11 against the live upstream STAC. See
[research/signals-damage.md](research/signals-damage.md) for full detail
and how each fact was checked.

| Upstream catalog | Upstream collection (exact URL) | `updated` | Slice here | Derives from |
|---|---|---|---|---|
| [UNOSAT Rapid Mapping Archive](https://source.coop/portolan-mirrors/unosat) | [`combined/damage-sites`](https://data.source.coop/portolan-mirrors/unosat/combined/damage-sites/collection.json) | 2026-11-22T09:39:07Z | `damage-assessments/unosat-gaza-damage` | CE20231007PSE and CE20210515PSE point rows from `combined/damage-sites`, plus polygons from `complex-emergencies/ce20231007pse/ce20231007pse-other-polygons/collection.json`. CE20140715PSE (2014 Gaza war) is CC-BY-NC-SA-3.0 only and must stay excluded |
| same | same | same | `damage-assessments/unosat-ukraine-damage` | CE20220223UKR point rows from `combined/damage-sites`, plus polygons from `complex-emergencies/ce20220223ukr/ce20220223ukr-damage-areas-cc_by_igo_3_0/collection.json` and `.../ce20220223ukr-damage-areas-cc_by_sa/collection.json` |
| [UNOSAT Rapid Mapping Archive](https://source.coop/portolan-mirrors/unosat) | [`complex-emergencies/ce20230415sdn/ce20230415sdn-other-polygons`](https://data.source.coop/portolan-mirrors/unosat/complex-emergencies/ce20230415sdn/ce20230415sdn-other-polygons/collection.json) | 2026-11-22T09:20:02Z | `damage-assessments/unosat-sudan-damage` | **Not** `combined/damage-sites`: CE20230415SDN has zero rows there (confirmed by query). The only Sudan layer is this polygon collection (23,646 damaged structures, El Fasher) |
| [UNOSAT Rapid Mapping Archive](https://source.coop/portolan-mirrors/unosat) | [`combined/damage-sites`](https://data.source.coop/portolan-mirrors/unosat/combined/damage-sites/collection.json) | 2026-11-22T09:39:07Z | `damage-assessments/unosat-syria-damage` | CE20130604SYR point rows from `combined/damage-sites`, plus polygons from `complex-emergencies/ce20130604syr/ce20130604syr-damage-areas-cc_by_4_0/collection.json` and `.../ce20130604syr-damage-areas-cc_by_sa/collection.json` |
| [NASA FIRMS Active Fire Detections](https://source.coop/portolan-mirrors/firms-catalog) | [`detections`](https://data.source.coop/portolan-mirrors/firms-catalog/detections/collection.json) | 2026-12-11T12:07:47Z | `signals/firms-conflict-fires` | VIIRS-only rows (375 m), `type = 0 OR type IS NULL` (vegetation fire, not dropping NRT rows which carry no `type`), inside the four zone bboxes in `tools/sources.d/signals.json`, from the start of each conflict. Adds `zone` and `zone_start_date`. The zones are Gaza/Israel/Lebanon, Ukraine, Sudan and Syria, each matched to a UNOSAT damage slice in this catalog. A `near_frontline` column is not possible, because this catalog hosts no frontline geometry. The two frontline sources forbid redistribution |

The upstream UNOSAT collection `combined/damage-sites` has 14
`table:columns` entries (confirmed by fetching the collection JSON and by a
`DESCRIBE` against the live parquet): `event`, `event_code`, `collection`,
`source_layer`, `source_file`, `license`, `damage_class`,
`damage_class_code`, `sensor_date`, `sensor`, `confidence`,
`assessment_epoch`, `geometry`, and a `bbox` struct column that an earlier
pass of this file omitted. The `complex-emergencies/` catalog has 17 event
subcatalogs (not a flat count of 106 "collections": each subcatalog holds
several per-layer-family collections, so the true count of leaf
collections is higher than the event count). Many events have both a CC
BY-NC-SA 3.0 layer and a CC BY-SA (or CC BY, or CC BY-3.0-IGO) layer under
the same family. The combined table and the slices here take the open and
share-alike layers only, as the combined collection does.

**Per-row license, confirmed by query.** Ran
`SELECT license, count(*) FROM read_parquet('.../combined/damage-sites/damage-sites.parquet') GROUP BY license`
on 2026-12-11. Distinct values present: `CC-BY-SA` (5,904,391 rows),
`CC-BY-4.0` (6,580 rows), `CC-BY-IGO-3.0` (5,034 rows). No `CC-BY-NC-SA`
rows are present, confirming the upstream's own claim that NC-SA
collections are left out. This supports the `share-alike` `license_class`
on all four UNOSAT slice entries (CC-BY-SA is the most restrictive of the
three licenses actually present).

The upstream FIRMS collection has 19 `table:columns` entries: `geometry`,
`acq_datetime`, `acq_date`, `sensor`, `satellite`, `instrument`, `quality`,
`version`, `brightness`, `bright_t31`, `bright_ti4`, `bright_ti5`, `scan`,
`track`, `frp`, `daynight`, `confidence`, `confidence_pct`, `type`. It also
publishes **A5** hexagonal-grid aggregates at resolutions 5, 8 and 10 (an
earlier pass of this file said H3; the upstream's own AGENTS.md names the
A5 grid, not H3), plus a rolling `fire-latest.pmtiles`. It is partitioned
Hive-style by `year` only (27 items, `year=2000` to `year=2026`, href
pattern `./year=<YYYY>/<YYYY>.json` pointing at
`detections/year=<YYYY>/detections.parquet`), one row per detection,
Hilbert-sorted within each year file. Read its AGENTS.md before writing
the slice: a date filter alone does not prune row groups, only `year=`
does.

## Used as references (no data here, a join recipe instead)

| Upstream catalog | Collections | Why the OSINT catalog needs it |
|---|---|---|
| [Fieldmaps international and subnational](https://source.coop/fieldmaps/international) (`fieldmaps-international`, `fieldmaps-subnational`) | ADM0 to ADM4 polygons, humanitarian and disaggregated views, CC0 and ODbL variants | Aggregate events per admin area. Join the Ukraine air-raid alerts by oblast and hromada name. Join HDX p-codes |
| [GAUL GeoParquet](https://parquetry.geomermaids.com/gaul/catalog/catalog.json) (`gaul-geoparquet`) | FAO GAUL admin boundaries | An alternative admin layer |
| [Natural Earth](https://parquetry.geomermaids.com/natural-earth/catalog/catalog.json) (`natural-earth`) | countries, populated places, ports (10m to 110m) | Basemap context, and country labels for the `iso3` join |
| [GHSL](https://source.coop/nlebovits/ghsl) (`ghsl`) | population 1975 to 2030 (100 m) | People exposed near events and damage |
| [WorldPop H3](https://parquetry.geomermaids.com/worldpop/catalog/catalog.json) (`worldpop-h3`) | `worldpop_2025` on H3 | Joins directly to `gdelt-event-grid` on the H3 cell |
| [Global Energy Monitor](https://source.coop/portolan-mirrors/global-energy-monitor-catalog) (`global-energy-monitor-catalog`) | power plants, LNG terminals, oil and gas pipelines, refineries, nuclear | Strikes on energy infrastructure. Shadow-fleet calls at oil terminals |
| [Overture](https://nlebovits.github.io/overture-portolan/catalog.json) (`overture-portolan`) | buildings, places, infrastructure, divisions | Building footprints under damage points, and place names for geocoding |
| [maritime-data-catalog](https://github.com/portolan-mirrors/maritime-data-catalog) (in progress, not yet registered) | ports, EEZs, maritime-zones lookup, piracy areas | Which zone a shadow-fleet port visit is in. The NGA World Port Index for GUR ports |
| [Kummu GDP per capita](https://data.source.coop/portolan-mirrors/kummu-gdp-pc/catalog.json) (`kummu-gdp-pc`) | GDP per capita grids, ADM0 to ADM2 | Context for conflict and economy |

Write each `reference` entry's AGENTS.md recipe against the live upstream
URL, and run it. Resolve each collection URL from the registry row's
`href`, never from this table.

## Checked, not relevant

`planet-disasterdata` holds post-event imagery from natural disasters
under CC BY-NC 4.0. It has no conflict coverage. `goes-fdc` is GOES fire
detections over CONUS only. The city and national SDI catalogs are out of
scope.

## Not in the registry (so this catalog mirrors them)

These have no Portolan catalog: UCDP, GDELT, POLECAT, CCC, VIEWS,
PRIO-GRID, the GUR war-sanctions portal, OFAC, the UK sanctions list,
Bellingcat, CIR Sudan Witness, GeoConfirmed, ICIJ Offshore Leaks, and the
Ukraine air-raid alert history. GDELT is big enough to stand as its own
catalog later. If it moves out, the `gdelt` group here becomes slices of
it.
