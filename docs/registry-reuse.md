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

| Upstream catalog | Upstream collection | Slice here | Filter |
|---|---|---|---|
| [UNOSAT Rapid Mapping Archive](https://source.coop/portolan-mirrors/unosat) (`unosat`, 1,215 collections) | `combined/damage-sites` (one table of damage points from 119 events; CC BY-NC-SA rows already left out) and the event subcatalogs under `complex-emergencies/` | `damage-assessments/unosat-gaza-damage`, `unosat-ukraine-damage`, `unosat-sudan-damage`, `unosat-syria-damage` | `event_code` in the conflict's events, such as `CE20231007PSE` and `CE20140715PSE` for Gaza, `CE20220223UKR` for Ukraine, `CE20230415SDN` for Sudan, `CE20130604SYR` for Syria. Add damage-area polygons from the event subcatalogs |
| [NASA FIRMS Active Fire Detections](https://source.coop/portolan-mirrors/firms-catalog) (`nasa-firms-active-fire`) | `detections` (MODIS and VIIRS since 2000, partitioned `year=`, CC0) | `signals/firms-conflict-fires` | the conflict-zone bboxes in `tools/sources.d/signals.json`, from the start of each conflict. Add `conflict_zone`, plus `near_frontline` once a frontline geometry is available |

The upstream UNOSAT collection `combined/damage-sites` has 13 columns:
`event`, `event_code`, `collection`, `source_layer`, `source_file`,
`license`, `damage_class`, `damage_class_code`, `sensor_date`, `sensor`,
`confidence`, `assessment_epoch`, `geometry`. The 106 collections under
`complex-emergencies/` carry each source's original columns and license.
Many events have both a CC BY-NC-SA 3.0 layer and a CC BY-SA layer. The
slice takes the open and share-alike layers only, as the combined
collection does.

The upstream FIRMS collection has 19 columns: `acq_datetime`, `sensor`,
`frp`, `confidence`, `daynight` and others. It also publishes H3
aggregates at resolutions 5, 8 and 10, and a PMTiles file. Read its
AGENTS.md before writing the slice.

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
