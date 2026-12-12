# Ukraine air-raid alerts, by oblast

[Open in data browser](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/osint-catalog/signals/ukraine-air-raid-alerts/collection.json) · [Source repository](https://github.com/portolan-mirrors/osint-catalog) · [Report a problem](https://github.com/portolan-mirrors/osint-catalog/issues) · [Hosting repository](https://source.coop/portolan-mirrors/osint-catalog)

License: [MIT License](https://github.com/Vadimkin/ukrainian-air-raid-sirens-dataset/blob/main/LICENSE).

## What a row is

**In this tiled map layer, a row is 1 Ukrainian oblast** (25 rows), with
all-time alert totals attached, and that oblast's own boundary as geometry.
It is not 1 alert. The source's own unit is an **alert interval**: 1
continuous period, as the producer's system recorded it, during which 1 named
place (an oblast, or since December 2025 mostly a raion or hromada) at 1
level was under an active air-raid alert, with a start time and an end time.
This collection carries that unit too, unaggregated, as the `raw-alerts`
asset below; it carries no geometry, because the source names a place and
gives no shape for it.

## 3 assets, 1 collection

| Asset | Row is | Geometry | Rows |
|---|---|---|---|
| `data` (this tiled, styled layer) | 1 oblast, all-time totals | Oblast (ADM1) polygon | 25 |
| `monthly-alerts` | 1 oblast x 1 calendar month | None | see `collection.json` |
| `raw-alerts` | 1 alert interval, as published | None | see `collection.json` |

`docs/research/signals-damage.md` records the intended shape for this
collection as polygons with alert hours and counts per admin area per month,
plus the raw alert table. This build keeps that 3-way split, but ties the
map geometry to the oblast total rather than to the oblast-month pair:
tiling the `monthly-alerts` asset's 1,363 oblast x month rows as
polygons would stack near-duplicate shapes at the same place with no time
filter in a static style, so only the last one written would ever render.
`monthly-alerts` carries the oblast x month breakdown instead, joinable to
this layer by `oblast` or `adm1_pcode`, for anyone building a time series or
their own month-by-month map.

## Geometry: oblast only, never finer

The source gives no geometry. This builder joins each oblast's own name (the
source's `oblast` column, with the ' oblast' suffix stripped and 'Kyiv City'
mapped to 'Kyiv') to the matching Fieldmaps Ukraine ADM1 polygon. All 25
oblast names in the source matched on the first try. Crimea and Sevastopol,
2 of Fieldmaps' 27 ADM1 units, never appear: the source's own README states
that 2 permanent, undocumented alerts (Luhansk oblast since 2022-04-04,
Crimea since 2022-12-10) are excluded as discrete intervals, so there is
nothing for either to join to inside most of the dataset's span.

Raion (139 units) and hromada (`1,769` units per Fieldmaps) geometry was
not attempted. Fieldmaps' own hromada names (e.g. "Ordzhonikidzevska") do not share a
format with the source's hromada names (e.g. "Umanska terytorialna
hromada"), and matching them without a reliable crosswalk risks attaching
the wrong polygon to a row. AGENTS.md says not to geocode more precisely
than the source; the safe reading of that here is to not try, rather than
guess. The source's own `level`, `raion` and `hromada` columns stay at full
fidelity on `raw-alerts`, for a reader who wants the finer unit without a
polygon.

## Coverage

| Measure | Value |
|---|---|
| Oblasts | 25 |
| Date range | 2022-03-15 to 2026-12-11 |
| Oblast-wide alerts (all time) | 65,554 |
| Hours under oblast-wide alert (all time) | 86,732 |
| Raion-level alerts (all time) | 120,721 |
| Hromada-level alerts (all time) | 21,720 |
| Alerts that reached Red (since Sept 2026) | 10,589 |
| Alerts that reached Yellow (since Sept 2026) | 11,976 |
| Raw alert intervals (`raw-alerts` asset) | 207,995 |

Oblasts with the most hours under oblast-wide alert:

| Oblast | Hours (oblast-level) | Oblast-wide alerts |
|---|---|---|
| Donetska oblast | 12,302.5 | 6,877 |
| Kharkivska oblast | 9,105.5 | 6,504 |
| Sumska oblast | 7,979.8 | 4,078 |
| Zaporizka oblast | 7,318.6 | 6,686 |
| Dnipropetrovska oblast | 5,399.9 | 5,565 |
| Poltavska oblast | 5,244.9 | 3,993 |
| Chernihivska oblast | 4,344.5 | 2,513 |
| Mykolaivska oblast | 4,201.3 | 3,681 |
| Kirovohradska oblast | 3,870.4 | 3,344 |
| Khersonska oblast | 3,781.6 | 3,575 |

Every number above comes from a DuckDB query the builder runs over the
published Parquet. See AGENTS.md for the queries.

## Quirks

- **Do not sum `alerts_oblast_level`, `alerts_raion_level` and
  `alerts_hromada_level` into 1 total.** The source's own Quick Start:
  "oblast-wide alerts only: raion and hromada alerts of the same oblast
  overlap" them, and each other. `hours_oblast_level` already follows that
  advice; the raion/hromada counts are kept separate on purpose, never
  folded into it.
- **An alert's duration is counted in the month it started**, even when it
  runs past the end of that month. `monthly-alerts`' own `hours_oblast_level`
  does not split an interval's hours across 2 months.
- **Raion-level alerts are recent.** Most alerts moved to raion granularity
  only from December 2025. A low raion- or hromada-level count in an oblast
  before then reflects the system, not a quiet oblast.
- **`alert_level` (red/yellow) starts in September 2026.** Before that, the
  source carries no level at all (`alert_level` is NULL on `raw-alerts`), so
  `alerts_red` and `alerts_yellow` are partial-history counts.
- **Some single alerts run for days or weeks.** The longest interval in the
  whole source is over 600 days, in a hromada on the Kharkiv front; this
  reflects a frontline area under sustained threat, not a parsing fault. See
  the source's own "Known gaps" section for 3 short windows (2026-08-29 to
  2026-09-02, 2026-09-07 to 2026-11-01, and 1 window in the volunteer data)
  where the feed itself has a documented hole.
- **The volunteer datasets are not mirrored here.** They cover only the
  oblast level and are not the source the producer calls authoritative; see
  [the producer's repository](https://github.com/Vadimkin/ukrainian-air-raid-sirens-dataset)
  for `volunteer_data_en.csv` / `volunteer_data_uk.csv` directly.

## What this must not be used for

Do not use this collection to target anything or anyone. It records when and
where an official alert system announced a threat, not where a strike
landed, and this catalog has not verified any interval against any other
source. Positions are the Fieldmaps oblast boundary, attached by this
catalog to a place the producer named; the producer publishes no position of
its own.

## Where to fix the data

An error in an alert interval belongs with the producer, through
[the repository's issues](https://github.com/Vadimkin/ukrainian-air-raid-sirens-dataset/issues)
or the contact in its README. A conversion error in this mirror, or the
geometry join, belongs in [an issue](https://github.com/portolan-mirrors/osint-catalog/issues) on this repository.

## Files

| Asset | File | Size |
|---|---|---|
| GeoParquet | [`ukraine-air-raid-alerts.parquet`](https://data.source.coop/portolan-mirrors/osint-catalog/signals/ukraine-air-raid-alerts/ukraine-air-raid-alerts.parquet) | 3.8 MB |
| PMTiles | [`ukraine-air-raid-alerts.pmtiles`](https://data.source.coop/portolan-mirrors/osint-catalog/signals/ukraine-air-raid-alerts/ukraine-air-raid-alerts.pmtiles) | 0.0 MB |
| GeoParquet | [`ukraine-air-raid-alerts-monthly.parquet`](https://data.source.coop/portolan-mirrors/osint-catalog/signals/ukraine-air-raid-alerts/ukraine-air-raid-alerts-monthly.parquet) | 0.0 MB |
| GeoParquet | [`ukraine-air-raid-alerts-raw.parquet`](https://data.source.coop/portolan-mirrors/osint-catalog/signals/ukraine-air-raid-alerts/ukraine-air-raid-alerts-raw.parquet) | 2.4 MB |

Row count: 25 (`table:row_count` in [collection.json](collection.json)).
Column meanings: `table:columns` in the same file, and the
[agent guide](AGENTS.md) for join keys, quirks and tested queries.

## Map styles

| Style | What it shows |
|---|---|
| Hours under oblast-wide alert (default) | Step by `hours_oblast_level` (bands 500, 1500, 3000, 6000), total hours of oblast-level alert, all time. The default: the source's own recommended, not-deliberately-double-counted measure (its README: compute hours from oblast-wide alerts only, because raion and hromada alerts of the same oblast overlap it). Luhanska oblast reads near zero because the source excludes its permanent, undocumented alert (in effect since 2022-04-04) as a discrete interval. |
| Number of oblast-wide alerts | Step by `alerts_oblast_level` (bands 500, 1500, 3000, 5000), count of alert intervals raised at the whole-oblast level, all time. |
| Hromada-level alert count | Step by `alerts_hromada_level` (bands 1000, 3000, 6000). Hromada-level alerts (the finest granularity the source publishes) became common only from December 2025, so a low value in an oblast can mean this granularity was simply not used yet there, not that the oblast was quiet. |
| Alerts that reached Red | Step by `alerts_red` (bands 50, 200, 600, 1500), count of alert intervals, any level, whose `alert_level` reached Red. The source only began recording a level in September 2026, so this undercounts the full history by construction. |

## Source and license

Producer: [Vadym Klymenko (Vadimkin) and contributors](https://github.com/Vadimkin/ukrainian-air-raid-sirens-dataset).
Original source: [Ukraine air-raid alert history (official dataset)](https://github.com/Vadimkin/ukrainian-air-raid-sirens-dataset).
Original files:

- [Official air-raid alert history, English (source CSV)](https://raw.githubusercontent.com/Vadimkin/ukrainian-air-raid-sirens-dataset/main/datasets/official_data_en.csv)

Mirrored release: **see collection.json `updated`**.

License: [MIT License](https://github.com/Vadimkin/ukrainian-air-raid-sirens-dataset/blob/main/LICENSE). 

Attribution: *Ukrainian Air Raid Sirens Dataset, Vadym Klymenko (Vadimkin) and contributors (https://github.com/Vadimkin/ukrainian-air-raid-sirens-dataset).*

Cite as: *Ukraine air-raid alert history (official dataset).*

Changes from the source: format conversion to GeoParquet 2.0 and PMTiles, snake_case column names and geometry built from the source coordinates. Columns marked *Derived.* are computed by this catalog; every other value is as published.
The producer does not endorse this mirror.
