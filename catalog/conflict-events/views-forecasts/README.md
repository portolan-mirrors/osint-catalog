# VIEWS fatality forecasts on PRIO-GRID

[Open in data browser](https://browser.portolan-sdi.org/#/external/data.source.coop/portolan-mirrors/osint-catalog/conflict-events/views-forecasts/collection.json) · [Source repository](https://github.com/portolan-mirrors/osint-catalog) · [Report a problem](https://github.com/portolan-mirrors/osint-catalog/issues) · [Hosting repository](https://source.coop/portolan-mirrors/osint-catalog)

License: [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Share-alike: attribution is required, and a database derived from this one must be released under the same terms.

## What this is

**A model forecast, not a record of what happened.** VIEWS (Violence &
Impacts Early-Warning System, a joint project of Uppsala University's
Department of Peace and Conflict Research and PRIO) runs an ensemble
statistical model, `fatalities003`, and publishes a rolling forecast of
state-based armed-conflict fatalities for every 0.5-degree PRIO-GRID cell
on Earth, 36 months into the future. Every row here is that
model's output for one cell in one future month. None of it is a reported
incident, and this catalog has not verified any of it, because there is
nothing yet to verify: the forecast window starts after this collection
was built.

## What a row is

One row is one PRIO-GRID cell's forecast for one calendar month, VIEWS' own
`pgm` (PRIO-GRID-month) grain. The same cell polygon repeats once per
forecast month: 13,110 cells x 36 months =
471,960 rows.

## Model and run

| | |
|---|---|
| Model | VIEWS `fatalities003` (ensemble; state-based armed conflict only) |
| Run | `fatalities003_2026_10_t01` |
| Forecast window | 2026-11-01 to 2029-10-01 (36 months) |
| Cells | 13,110 (of PRIO-GRID's full `259,200`-cell global grid; VIEWS forecasts only the subset it models) |
| Grain | one row per cell per forecast month |

## Coverage

`main_mean` (predicted fatalities per cell-month) ranges 0.0000
to 1196.2560, mean 0.2705: almost every cell-month
sees no predicted state-based fighting at all, and a small number of
cells carry almost all of the predicted violence. `main_dich` (predicted
probability of at least 1 battle-related death that month in that cell)
ranges 0.0000 to 1.0000.

## Join to PRIO-GRID

This collection carries no geometry of its own: every polygon is joined
from this catalog's own [conflict-events/priogrid-cells](../priogrid-cells/README.md)
on PRIO-GRID's own cell id (VIEWS' `pg_id`, renamed `priogrid_gid` here, to
`priogrid-cells`' `gid`). At build time, every one of VIEWS'
13,110 distinct cell ids in this run matched a
`priogrid-cells` cell (100.0% join rate; see AGENTS.md for the exact
query and its result). UCDP's GED, Candidate
and VPP collections already carry the same `priogrid_gid`-style key, so
this collection, the grid and the UCDP event collections all join on one
id.

## Why this is not in `all-conflict-events`

Two independent reasons, both already decided in docs/HANDOFF.md:

1. It is a forecast, not an observed event. `all-conflict-events` is built
   only from this catalog's reported-event collections.
2. VIEWS is CC BY-SA 4.0 (share-alike). `all-conflict-events` takes open
   and share-alike inputs that are also observed events; a forecast fails
   the first test regardless of license.

## What this must not be used for

Do not read a cell's predicted probability or predicted fatality count as
a report that violence happened, is happening, or will certainly happen
there. It is one model's statistical estimate, built from historical
patterns, and VIEWS itself publishes forecast-evaluation metrics because
the model is imperfect by construction. Do not use this collection to
target anything or anyone, and do not present a forecast cell as a
confirmed incident location in `all-conflict-events` or any other
observed-event layer in this catalog.

## Licence

License: [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Share-alike: attribution is required, and a database derived from this one must be released under the same terms.

## Where to fix the data

A modelling or data error belongs with VIEWS, through
[viewsforecasting.org](https://viewsforecasting.org/) or
info@viewsforecasting.org (the contact VIEWS names on its data page for
uses beyond its CC BY-SA terms). A join, conversion or documentation error
in this mirror belongs in [an issue](https://github.com/portolan-mirrors/osint-catalog/issues) on this repository.

## Files

| Asset | File | Size |
|---|---|---|
| GeoParquet | [`views-forecasts.parquet`](https://data.source.coop/portolan-mirrors/osint-catalog/conflict-events/views-forecasts/views-forecasts.parquet) | 2.5 MB |
| PMTiles | [`views-forecasts.pmtiles`](https://data.source.coop/portolan-mirrors/osint-catalog/conflict-events/views-forecasts/views-forecasts.pmtiles) | 3.4 MB |

Row count: 471,960 (`table:row_count` in [collection.json](collection.json)).
Column meanings: `table:columns` in the same file, and the
[agent guide](AGENTS.md) for join keys, quirks and tested queries.

## Map styles

| Style | What it shows |
|---|---|
| Predicted fatalities (default) | Colour by `main_mean`, VIEWS' point prediction of state-based-conflict fatalities for this cell-month, step bands on a red ramp. The default: this is the one column a reader opening this layer wants first, and every tile and popup also carries `forecast_date`, so the model-prediction caveat in the README is never far from the number. |
| Predicted probability of conflict | Colour by `main_dich`: VIEWS' predicted probability of at least 1 battle-related death in this cell-month, step bands. |
| Predicted log fatalities | Colour by `main_mean_ln`, the model's native ln(fatalities+1) output scale. Separates the long tail of low-but-nonzero cells more finely than `main_mean`'s own bands. |
| Forecast month | Colour by `forecast_date`, oldest (this run's first forecast month) palest to newest darkest. Every cell in the data carries all 36 months, so this style shows which month a reader is viewing, not which cells have a forecast. |

## Source and license

Producer: [Violence & Impacts Early-Warning System (VIEWS), Uppsala University / PRIO](https://viewsforecasting.org/).
Original source: [VIEWS fatality forecasts, PRIO-GRID-month](https://viewsforecasting.org/data/).
Original files:

- [pgm forecasts, run 2026-10](https://viewsforecasting.org/wp-content/uploads/2026/11/fatalities003_2026_10_t01_pgm.csv)

Mirrored release: **fatalities003_2026_10_t01 (forecast window 2026-11 to 2029-10)**.

License: [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Confirmed 2026-12-11 on https://viewsforecasting.org/data/, exact text: 'Dataset: fatalities003_2026_10_t01 License: CC by-SA 4.0 (Share-Alike) For uses beyond what the license above permits, please contact info@viewsforecasting.org.' No separate citation string found on this page; check the API User Guide or codebook before publishing.

Attribution: *Source: VIEWS (Violence & Impacts Early-Warning System), Uppsala University Department of Peace and Conflict Research / PRIO, viewsforecasting.org. Model: fatalities003.*

Cite as: *VIEWS (Violence & Impacts Early-Warning System), fatalities003 forecast, run fatalities003_2026_10_t01, viewsforecasting.org/data/ (no separate citation string is published on the data page itself; for uses beyond the stated CC BY-SA 4.0 terms VIEWS asks a user to contact info@viewsforecasting.org, exact text confirmed 2026-12-11).*

Changes from the source: format conversion to GeoParquet 2.0 and PMTiles, snake_case column names and geometry built from the source coordinates. Columns marked *Derived.* are computed by this catalog; every other value is as published.
The producer does not endorse this mirror.
