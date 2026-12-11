# GUR Shadow Fleet — Build Runbook

This repo builds a Portolan/STAC catalog of GUR shadow fleet data and publishes it
to source.coop. Five collections: **vessels**, **ports**, **visits** (all GeoParquet
with PMTiles tilesets) plus **companies** and **masters** (plain Parquet).

---

## Legal caveat

Data is sourced from GUR (Ukraine's Main Directorate of Intelligence) at
<https://war-sanctions.gur.gov.ua>. **No open license has been granted.** All
rights remain with GUR. Do not redistribute the raw scraped data; the catalog
is published solely for research and due-diligence use. See `catalog/RIGHTS.md`.

---

## External tool requirements

Two tools must be installed separately (not in `pyproject.toml`):

- **gpio** (geoparquet-io) — converts staged Parquet to GeoParquet 2.0 with
  Hilbert clustering and ZSTD compression. Get it from
  <https://github.com/geoparquet/geoparquet-io>.
- **tippecanoe** — builds PMTiles from GeoJSON/GeoParquet. On macOS:
  `brew install tippecanoe`.

Both are invoked as subprocesses by `scripts/build_tiles.py`.

---

## Pipeline order

```
scripts/scrape.py → scripts/parse.py → scripts/build_tiles.py → scripts/build_catalog.py → scripts/publish.py
```

### 1. scrape.py

Fetches vessel, port, visit, company, and master listing pages from GUR and writes
raw HTML + extracted JSON to `scripts/cache/`. Pages are cached by URL — on re-runs
cached pages are reused without re-fetching. Pass `--refresh` to force re-fetching
from source.

```bash
python scripts/scrape.py            # fetch all (uses cache)
python scripts/scrape.py --refresh  # re-fetch all from source
python scripts/scrape.py 50         # limit to 50 vessels (dev/test)
```

Output: `scripts/cache/scraped.json`

### 2. parse.py

Reads `scripts/cache/scraped.json`, normalises fields, and writes five Parquet
files into `catalog/<collection>/<collection>.parquet`.

```bash
python scripts/parse.py
```

### 3. build_tiles.py

Converts the three geo collections (vessels, ports, visits) to GeoParquet 2.0
using `gpio`, then builds a PMTiles tileset per collection using `tippecanoe`.

```bash
python scripts/build_tiles.py
```

Outputs: `catalog/<collection>/<collection>.pmtiles`

### 4. build_catalog.py

Writes `catalog/catalog.json` (root STAC catalog), one `collection.json` per
collection with `table:columns` metadata, `llms.txt` usage docs, and
`RIGHTS.md`.

```bash
python scripts/build_catalog.py
```

### 5. publish.py

Dry-run first to see what would be uploaded, then confirm:

```bash
python scripts/publish.py           # dry-run: prints file list
python scripts/publish.py --confirm # uploads to source.coop via S3 API
```

Requires AWS credentials (or source.coop S3-compatible credentials) configured
in the environment. The bucket and prefix come from `catalog.publish.yaml`.

---

## Refresh cadence

The GUR list is updated irregularly; a daily or weekly re-run is reasonable.
Because `scrape.py` reuses cached pages, a full re-run costs only the
pages that actually changed (usually a few dozen).

Recommended cron: daily at off-peak hours; commit the updated catalog files and
re-publish.

---

## Dev setup

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
pytest
```

Tests in `tests/` include:

- `test_links.py` / `test_schema.py` — skip until `catalog/` is built; they
  verify STAC link resolution and that `table:columns` matches actual Parquet
  columns.
- All other tests run against fixtures and pass without a built catalog.

---

## Key gotchas

- `scripts/cache/` is git-ignored; never commit it.
- `publish.py` uses the S3 API pointed at source.coop — set `AWS_ACCESS_KEY_ID`,
  `AWS_SECRET_ACCESS_KEY`, and `AWS_ENDPOINT_URL` (source.coop's S3 endpoint)
  before running with `--confirm`.
- `catalog.publish.yaml` contains the `write_prefix` (S3 path) and `public_base`
  (HTTPS URL) — update these if the destination bucket changes.
- gpio and tippecanoe must be on `$PATH` when running `build_tiles.py`.
