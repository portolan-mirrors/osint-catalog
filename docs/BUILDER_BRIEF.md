# Brief for the first build and for each builder

Read this before you add tooling or write `tools/collections/build_<id>.py`.
The repository rules are in [AGENTS.md](../AGENTS.md). The build order and
the decisions are in [HANDOFF.md](HANDOFF.md).

## Step 0: bring in the tooling (once)

This repository starts with no shared `tools/*.py` and no catalog
`tests/`. Copy them from
[maritime-data-catalog](https://github.com/portolan-mirrors/maritime-data-catalog)
(local checkout `~/repos/maritime-data-catalog`) and rename them. Do not
write new ones.

| Sibling file | Here | Change |
|---|---|---|
| `tools/marcommon.py` | `tools/osintcommon.py` | catalog id `osint-catalog`, bucket prefix, host provider, `TILING_DEFAULTS` (below), a `slice` helper (below) |
| `tools/eunat.py`, `style_sheet.py`, `icons.py`, `thumbnail.py` | same names | glyphs and palettes for OSINT themes |
| `tools/make_catalog.py` | same | groups from AGENTS.md; root "Which collection do I want?" table; root and group **Licenses** tables from `license_class`, adding `rights-reserved`; `link-only`, `slice` and `reference` modes; featured `all-conflict-events` at the root |
| `tools/publish.py`, `upload_data.py`, `prune_bucket.py`, `check_sync.py` | same | prefix `portolan-mirrors/osint-catalog`; keep `.tif` in the upload allow-list |
| `tools/derived_common.py` | same | as needed by `all-conflict-events` and `sanctioned-vessels` |
| `tools/build_all.sh` | same | list of builders; add `--skip-heavy` to skip GDELT |
| `tests/*.py` | same | env var `MARITIME_QUERY_REMOTE` becomes `OSINT_QUERY_REMOTE` (already done in `.github/workflows/publish.yml`); add `tests/test_tiles.py` (below) |
| `tools/sources.json` | same | groups and `featured` list; merge `tools/sources.d/*.json` |

The `osmcommon.py`, `mrcommon.py`, `emodnet_ha.py` and `boem.py` files are
maritime-specific. Do not copy them.

The CI gates in `.github/workflows/ci.yml` switch on once
`tests/run_all.py` exists.

## The GUR shadow-fleet port (do this first)

The unpublished `~/repos/gur-shadow-fleet` build is already in this
repository:

| Path | What it is |
|---|---|
| `tools/gur/` | the scraper and parser package (`fetch`, `parse_listing`, `parse_vessel`, `parse_masters`, `extract`, `derive`, `tables`, `tiles`, `stac`, `docs`, `publish`), plus the old `scrape.py` and `parse.py` entry points |
| `tools/gur/pyproject.gur-original.toml` | the old package's dependencies |
| `tests/gur/` | its tests and HTML fixtures. Most run on fixtures, with no network |
| `sources/gur-war-sanctions/cache/` | the 148 MB page cache from the June 2026 scrape (git-ignored). A re-scrape reuses it |
| `staging/gur-v0.1/` | the v0.1 built Parquet, PMTiles and STAC (git-ignored), for comparison |
| `docs/research/gur-v0.1-metadata/` | the v0.1 collection JSON, READMEs, llms.txt, styles and RIGHTS.md, as the start of the dossier |
| `docs/research/gur-original-runbook.md` | the old repo's runbook |

Port steps:

1. Make `tools/gur/` importable from `tools/collections/build_gur-*.py`.
   Fix imports in `tests/gur/` so they run under `tests/run_all.py`.
2. The old `stac.py`, `docs.py`, `tiles.py` (tippecanoe) and `publish.py`
   are replaced by sibling tooling (`make_catalog.py`, the tylertoo helper,
   `publish.py`). Keep the scrape, parse, derive and tables code. Delete
   the replaced modules only when the new builders pass the tests.
3. Collections: `gur-vessels`, `gur-ports`, `gur-port-visits`,
   `gur-companies`, `gur-masters`. The v0.1 vessels table has no geometry
   (no position column was found), so `gur-vessels` is tabular unless a
   re-scrape finds positions. The join to the map goes through
   `gur-port-visits`. Verify this on the data.
4. `gur-masters`: drop `dob` and `tin` (HANDOFF decision 2).
5. Re-scrape with the cache (`--refresh` only for pages that changed).
   GUR's list has grown since June 2026. Report the old and new counts.
6. The v0.1 metadata has `table:columns` and READMEs worth keeping. Carry
   the column descriptions forward and re-check each against the site.
7. GUR has more sections than the shadow fleet: aircraft, components in
   weapons, unmanned systems, Rostec. They are recorded in
   `tools/sources.d/shadow-fleet-sanctions.json` as tier 2 leads. Look at
   them once the five tables are published.

## Inputs every builder must read

- The group's dossier in `docs/research/`. Every column description and
  every sentence in the generated README and AGENTS.md must be one of:
  - **attested**: from the producer's own page or data dictionary, with
    the link;
  - **researched**: from another page, with the link;
  - **derived**: computed at build time, with the query in AGENTS.md.

  Anything else is invention. When a meaning is unknown, say so.
- The registry entry in `tools/sources.d/<group>.json`. When the source
  page disagrees with the entry (version, URL, license), fix the entry and
  record the correction in the dossier.
- For `slice` and `reference` entries, read
  [registry-reuse.md](registry-reuse.md) and the upstream catalog's own
  AGENTS.md before you write anything.

## Slices of other Portolan catalogs

A slice reads the upstream GeoParquet over HTTP with DuckDB range
requests, filters it, adds columns, and writes its own GeoParquet. The
upstream is a Portolan catalog, so its STAC is the source of truth.

- Read the upstream `collection.json` at build time, not a hardcoded file
  list. Follow its `item` links (FIRMS is partitioned `year=YYYY/`).
- Record the upstream collection URL and its `updated` timestamp in the
  slice's `processing_notes`, and add a `derived_from` link to the
  upstream `collection.json`.
- Providers: the original producer (NASA, UNOSAT) as `producer` and
  `licensor`; the upstream Portolan catalog's host as `processor`; this
  catalog's host last, as `host`.
- The license is the upstream license. A UNOSAT slice keeps each row's
  `license` column, and it leaves out the CC BY-NC-SA rows, as the
  upstream combined collection does.
- Put the filter in AGENTS.md as a query that runs against the upstream,
  so a reader can rebuild the slice or widen it.

## Data rules

- GeoParquet 2.0, Hilbert-sorted, bbox column, zstd. Geometry in CRS84.
  Write through `osintcommon.gpio_sort` or DuckDB
  `COPY ... (FORMAT parquet, GEOPARQUET_VERSION 'V2')`. Never make ogr2ogr
  the last writer.
- Keep every source row, with NULL geometry where the source has none.
  Report the total, with-geometry and tiled counts in README and AGENTS.md.
- snake_case column names. Name the source column in each description.
- Decode coded columns into a companion `*_desc` from a cited code list:
  CAMEO for GDELT, UCDP `type_of_violence` and `where_prec`, the UNOSAT
  damage classes.
- **Event collections share a core**: `event_id`, `event_date` (DATE),
  `iso3`, `geo_precision` (a normalized `exact`, `locality`, `adm2`,
  `adm1`, `country`), `fatalities` where the source has it, `source_url`
  where the source has it. `all-conflict-events` is built from this core.
- **Geo precision is a first-class column.** GDELT puts 21% of events on a
  country centroid and 17% on a province centroid (measured 2026-12-11).
  UCDP has `where_prec`. Styles must be able to separate precise from
  centroid points, and READMEs must say how many of each there are.
- Large partitioned collections (GDELT, the FIRMS slice) partition
  Hive-style (`year=YYYY/month=MM/`) and expose an `items.parquet`
  collection mirror (PORTO-FMT-040).

## duckdb-spatial limits

The maritime builders measured these, and they still apply:

- `ST_Distance_Spheroid` and `ST_Length_Spheroid` return NaN, and
  `ST_DWithin_Spheroid` is unusable. Use a degree-box prefilter plus
  `ST_Distance_Sphere` (POINT only).
- In `ST_Transform`, label lon/lat geometry `'OGC:CRS84'`, never
  `'EPSG:4326'`: that label swaps the axes.

## Tiles

- Tile with tylertoo (`~/repos/tylertoo/target/release/tylertoo`), never
  tippecanoe. This replaces the old GUR `tiles.py`.
- **Points: keep as many as fit.** The maintainer wants the maximum number
  of points visible at every zoom within a 500 KB compressed tile.
  `TILING_DEFAULTS["point"]` is:

  ```text
  --no-density-drop --point-thinning 0.5
  --max-compressed-tile-size 500K
  --valve-scope tile --size-valve drop
  ```

  `--no-density-drop` removes the per-level budget. A small
  `--point-thinning` cell keeps near-duplicates apart only at sub-pixel
  distance. `--valve-scope tile` lets each tile keep as much as its own
  500 KB allows, rather than fading thinning across neighbors. For small
  collections (all of GUR, Bellingcat, UCDP Candidate), go down to
  `--point-thinning 0.25`, and check that every feature is present at z0.
- After every tiling run, record `tylertoo stats --json` in the
  collection's AGENTS.md: features kept at z0 to z4 against the total, and
  the largest compressed tile.
- `tests/test_tiles.py` asserts that no tile exceeds 500 KB compressed,
  and that a collection under 50,000 points keeps all of them at z0.
- GDELT is too dense for one archive across the full period. Tile
  `gdelt-conflict-events` for all years. Tile `gdelt-events` for the
  trailing 12 months only. `gdelt-event-grid` (H3 polygons) shows the full
  history.
- Polygons: keep the maritime defaults (`--collapse
  --polygon-visibility 0`). The UNOSAT damage areas and the air-raid
  admin polygons start at z0.

## Styles

- Ship 5 or more styles wherever the data supports distinct readings (3 at
  minimum). One is the default. Use palettes that differ from sibling
  collections. The style plan per collection is in
  [research/styles-plan.md](research/styles-plan.md). Check each one
  against a DuckDB distribution before you write it.
- The browser derives a legend from a `match` or `step` color on a circle
  or fill layer. Before you rely on that, check the current
  [portolanStyles.js](https://github.com/portolan-sdi/portolan-browser/blob/main/src/utils/portolanStyles.js).
  Line layers get no legend, so say so in the style description.
- Every `match` branch value must occur in the data.
- A `circle` layer on a polygon or line source needs a geometry-type filter
  (`eunat.POINT_ONLY`).
- Incident maps: use no gore-coded palettes, and do not use red for "all
  events". Keep red for fatalities and destruction, so it carries meaning.

## Docs

The maintainer wants exemplars of the Portolan spec best practices, not
minimum-compliant ones:

- Every `table:columns` entry carries a real description: what the value
  means, its units, its range or code list, the producer's own column name,
  and a link to the producer's codebook where one exists. The UCDP GED
  codebook, the GDELT Event and GKG codebooks, and the CAMEO manual are
  all public.
- Descriptions link generously: the producer's dataset page, the codebook,
  the license page, the download endpoint, the upstream Portolan
  collection for slices, and related collections in this catalog.
- State data caveats where the reader will hit them:
  - coverage limits, vintage and cadence;
  - geo-precision shares;
  - machine-coded vs human-curated;
  - who verified a position;
  - and what the collection must not be used for.
- README: what a row is, coverage with computed numbers, quirks, the
  license in the producer's words, where to fix data upstream, and further
  reading.
- AGENTS.md: keys, CRS, quirks, and a DuckDB recipe that joins the
  collection to at least one other collection in this catalog. Every SQL
  fence must run against the local file.
- No hand-typed numbers in prose. See "Numbers in the documentation" below.

## Numbers in the documentation

A number in a README is correct only while it matches the data. This
catalog keeps them correct by one rule.

**Compute every number about this catalog's own data in the builder, and
format it into the README.** `tools/refresh.py` runs the builder as a
subprocess when a source changes, and the builder rewrites
`collection.json`, `README.md` and `AGENTS.md` from the new data. A
computed number is rewritten with the data, so it never goes stale.

**Never write a number about this catalog's own data as a literal.** A
literal in a builder, or in a `tools/sources.d/*.json` note, is copied
into the README and stays there after the next refresh changes the data.
This is the one way a number in this catalog goes wrong.

3 kinds of number are not measurements of this catalog's data, and they
stay as literals. Write each one in backticks, so
`tests/test_no_data_numbers.py` reads it as a value and not as a claim:

- A constant of an external definition. PRIO-GRID has `259,200` cells by
  construction.
- A category boundary. The Crowd Counting Consortium size classes are
  `1,000` to `9,999` and `10,000` and above.
- A fact about an upstream service or an earlier version, with the date it
  was measured. These describe something outside this catalog, so a
  refresh of this catalog does not change them.

State a count once. A group README and the root README get their counts
from `tools/make_catalog.py`, which reads `table:row_count`. Do not repeat
a collection's count in a registry note.

## link-only and reference collections

**link-only:** `collection.json`, README and AGENTS.md only. Links:
- `source`, to the producer's page;
- `license`, to the terms;
- `related`, to the open alternative in this catalog.

There are no `data` assets, no tiles, and no thumbnail rendered from the
producer's data. The README says plainly why the data is not here, and
quotes the clause.

**reference:** `collection.json`, README and AGENTS.md only. Links:
- `related` and `via`, to the upstream Portolan collection;
- `license`, the upstream license.

AGENTS.md gives a tested recipe that joins the upstream to collections
here, such as UCDP events per Fieldmaps ADM1, or GUR port visits near GEM
LNG terminals.
