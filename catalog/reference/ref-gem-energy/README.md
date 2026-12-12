# Reference: Global Energy Monitor LNG terminals

[Open in data browser](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/osint-catalog/reference/ref-gem-energy/collection.json) · [Source repository](https://github.com/portolan-mirrors/osint-catalog) · [Report a problem](https://github.com/portolan-mirrors/osint-catalog/issues) · [Hosting repository](https://source.coop/portolan-mirrors/osint-catalog)

License: [Creative Commons Attribution 4.0 International (CC BY 4.0)](https://creativecommons.org/licenses/by/4.0/).

## What this points at

The [Global Energy Monitor mirror](https://data.source.coop/portolan-mirrors/global-energy-monitor-catalog/catalog.json)
publishes asset-level energy infrastructure: power plants, pipelines,
terminals and more, grouped by theme (coal, oil and gas, renewables, heavy
industry, energy transition, finance). This collection carries no data of
its own: it names [`oil-and-gas/lng-terminals`](https://data.source.coop/portolan-mirrors/global-energy-monitor-catalog/oil-and-gas/lng-terminals/collection.json), the
layer with the clearest maritime-call relationship to this catalog's own
shadow-fleet ports. The same `oil-and-gas` sub-catalog also has gas and oil
pipelines, extraction fields and oil/gas power plants, not used here.

## What the recipe found

For every Russian port in `shadow-fleet-sanctions/gur-ports`, the nearest
LNG terminal within 150 km, in 2.2 seconds:

| GUR port | Country | LNG terminal | Status | Distance (km) |
|---|---|---|---|---|
| Vysotsk | russia | T1 | idled | 0.9 |
| Vysotsk | russia | Expansion | idled | 0.9 |
| Vysotsk | russia | T2 | idled | 0.9 |
| Belokamenka | russia | T2 | proposed | 1.3 |
| Belokamenka | russia | T3 | proposed | 1.3 |
| Belokamenka | russia | T1 | proposed | 1.3 |
| Roslyakovo | russia | T1 | proposed | 2.9 |
| Roslyakovo | russia | T3 | proposed | 2.9 |
| Roslyakovo | russia | T2 | proposed | 2.9 |
| Severomorsk | russia | T1 | proposed | 5.6 |

A Russian port sitting beside an active LNG terminal is a plausible call
reason worth checking against `shadow-fleet-sanctions/gur-port-visits`.

## What this must not be used for

This collection carries no data of its own. The join above uses
`shadow-fleet-sanctions/gur-ports`, whose own README states that GUR's
positions and vessel-port connections are unverified by this catalog; a
distance to an LNG terminal does not itself prove a call's purpose.

## Files

| Asset | File | Size |
|---|---|---|
| GeoParquet | [`lng-terminals.parquet`](https://data.source.coop/portolan-mirrors/global-energy-monitor-catalog/oil-and-gas/lng-terminals/lng-terminals.parquet) | upstream |

Pixel grid, CRS and per-band data type, nodata and statistics: `proj:` and
`raster:bands` on the data asset in [collection.json](collection.json). The
[agent guide](AGENTS.md) has the sampling recipes and the quirks.

## Source and license

Producer: [Global Energy Monitor](https://globalenergymonitor.org).
Original source: [Global Energy Monitor: LNG terminals (Global Gas Infrastructure Tracker, October 2026)](https://data.source.coop/portolan-mirrors/global-energy-monitor-catalog/oil-and-gas/lng-terminals/collection.json).

Mirrored release: **see collection.json `updated`**.

License: [Creative Commons Attribution 4.0 International (CC BY 4.0)](https://creativecommons.org/licenses/by/4.0/). 

Attribution: *Global Energy Monitor, Global Gas Infrastructure Tracker*

Cite as: *Global Energy Monitor: LNG terminals (Global Gas Infrastructure Tracker, October 2026).*

Changes from the source: format conversion to GeoParquet 2.0 and PMTiles, snake_case column names and geometry built from the source coordinates. Columns marked *Derived.* are computed by this catalog; every other value is as published.
The producer does not endorse this mirror.
