# Automated refresh

How this catalog re-extracts a mirrored collection on a schedule, with no
agent or person taking part after this document and the tooling it
describes are merged. Follows the `portolan:automated-catalog-updates`
skill; read that skill first if you have not. This page documents the
osint-catalog-specific choices on top of it, at the depth of the skill's
own reference catalogs' `docs/refresh.md` (phl-housing-demo,
pergamino-ide-catalog).

## The three files

| File | Owned by | Holds |
|---|---|---|
| `tools/refresh.json` | this tooling | One entry per auto-updating collection: which probe, the probe URL(s), `min_days` and why, `cadence_source`. Never `tools/sources.d/*.json` -- those files belong to each collection's builder. |
| `tools/refresh_state.json` | `tools/refresh.py`, rewritten every run | The last probe value seen, the date of the last published version, the last row hash, per collection id. Committed alongside `catalog/` so the next run (possibly a different runner) knows what the last run saw. |
| `tools/refresh.py` | this tooling | The runner: probe, decide, extract, hash, archive, record, gate, publish. |

Nothing here edits `tools/sources.d/*.json`, `tools/osintcommon.py`,
`tools/make_catalog.py`, `tools/thumbnail_render.py`,
`tools/derived_common.py`, or any file under `catalog/` or
`tools/collections/` except by calling the existing, unmodified builder for
a collection as a subprocess, exactly as `tools/build_all.sh` already does.
`tools/refresh.py` only reads the registry; it never writes it.

## Running it

```
python3 tools/refresh.py --seed      # adopt the current build as the baseline
python3 tools/refresh.py --dry-run
python3 tools/refresh.py --dry-run --collections gur-vessels,ofac-sdn-vessels-aircraft
python3 tools/refresh.py --force --collections cir-sudan-witness
python3 tools/refresh.py --no-publish   # extract and gate; skip upload_data.py/publish.py
python3 tools/refresh.py                # the scheduled run: every due collection, published
```

`--dry-run` makes a real network request for every probe except a GUR
collection's (see "Being polite to GUR" below) and a derived collection's
(which reads only local `collection.json` files). It changes nothing on
disk and calls no builder.

### Seeding the state

`decide_due()` treats a collection with no state entry as due. That rule
is right for a new collection. It is wrong for a collection this catalog
already built and published by hand, because the first scheduled run then
re-extracts every one of them in one job.

`--seed` records what a successful run would have recorded, and it
extracts nothing:

- the current probe value, so the next run compares against today's source
- `last_version_date`, taken from the published `collection.json`
  `updated` date, so `min_days` counts from the real version date
- `last_row_hash` of the staged GeoParquet, so the next extract can tell
  an unchanged source from a changed one

Run it once, after the first manual build, and commit
`tools/refresh_state.json`. Check the result with `--dry-run`. Every
seeded collection should report "not due". A collection that is not built
yet is skipped, and it stays due until a builder runs.

## Probes

One request per collection, cheap by design, read in full in
`tools/refresh.py`'s `PROBES` dict:

| Probe | What it reads | Used by |
|---|---|---|
| `none` | Nothing. `min_days` alone decides whether to extract; the row hash decides whether to publish. | The 8 GUR collections, `bellingcat-ukraine-civilian-harm` -- no cheap edit signal exists for any of them. |
| `http_header` | `HEAD` the probe URL; `Last-Modified`, falling back to `ETag`. | `ofac-sdn-vessels-aircraft`, `uk-sanctions-list` -- full-file replacements with no documented schedule. |
| `arcgis_edit_date` | `GET <layer>?f=json`; `editingInfo.dataLastEditDate`, falling back to `lastEditDate`. | `cir-sudan-witness` -- the one source in this catalog with a real per-edit signal. |
| `github_commit` | GitHub's commits API, scoped to one file path; the latest commit's sha and date. | `ukraine-air-raid-alerts`. |
| `dataverse_version` | Harvard Dataverse's dataset API; `latestVersion.lastUpdateTime`. | `crowd-counting-consortium`. |
| `page_pattern` | `GET` a page; the largest regex match of a configured pattern (a filename that encodes a version). | `ucdp-ged`, `ucdp-candidate`, `ucdp-violent-political-protest` -- all 3 share one page fetch, cached per run. |
| `text_probe` | `GET` a small text file; its raw contents. | `gdelt-conflict-events` (GDELT's own `lastupdate.txt`). |
| `portolan_collection` | `GET` an upstream Portolan catalog's `collection.json`; its `updated` field. | The 4 UNOSAT slices, `firms-conflict-fires` -- the cheapest, most reliable probe in the whole catalog: one small GET of metadata someone else already maintains. |
| `derived` (special-cased in `decide_due`, not a function in `PROBES`) | Each dependency's own built `collection.json` `updated` field, compared to this collection's own `updated`. No network call. | `all-conflict-events`, `sanctioned-vessels`. |

Every probe URL, its `min_days` and the reasoning for that number live in
`tools/refresh.json`'s `min_days_reason` and `cadence_source` fields --
read that file directly rather than this table for the exact wording and
citation.

## Being polite to GUR

The 8 GUR collections split into two scrape groups that each share one
cache file (`tools/collections/gur_common.py`'s `scraped.json` for
`gur-vessels`, `gur-ports`, `gur-port-visits`, `gur-companies`,
`gur-masters`; `gur_mic_common.py`'s cache for `gur-rostec`,
`gur-unmanned-systems`, `gur-weapon-components`). A run due on 3 of the 5
`gur-main` ids must scrape GUR's server once, not 3 times.
`tools/refresh.py` tracks which `scrape_group` it has already refreshed
this run and sets `GUR_REFRESH=1` only on the first builder subprocess per
group; every later builder in the same group reads the cache that first
run just wrote, with `GUR_REFRESH` unset.

`--dry-run` never scrapes GUR at all: the `none` probe makes no network
call, by design (see the table above), so a dry run only evaluates
`min_days` for these 9 collections and reports "no cheap edit signal;
only N of min_days days have passed" or "due; extracting to check the row
hash." The real scrape only happens on an actual due extraction, at most
once per scrape group per run, and `min_days=7` (see `tools/refresh.json`)
keeps that to about once a week.

## Due collections

`decide_due()` in `tools/refresh.py` implements the skill's "Due
collections" rule: due when the edit signal moved past the last check (or
there is no prior state at all -- the first version of a collection is
always due) **and** at least `min_days` have passed since the last
*published version* (not since the last check). A collection whose probe
moves every day but whose `min_days` is 7 gets checked daily and
published at most weekly. `--force` skips both conditions but still will
not publish a version whose row hash is unchanged.

For the `none` probe, there is no "edit signal moved" test -- `min_days`
alone decides whether to extract, and the row hash (next section) decides
whether to publish.

For the `derived` probe, "the edit signal moved" means "at least one
dependency's `collection.json` `updated` is newer than this collection's
own `updated`"; `min_days` is a 1-day floor against two inputs changing on
the same day, not a real throttle.

## Skip versions that change nothing

Before publishing anything, `tools/refresh.py` always runs the builder
into place and then computes

```sql
INSTALL spatial; LOAD spatial;
SELECT sum(hash(t)::HUGEINT)::VARCHAR || ':' || count(*)
FROM (
  SELECT * REPLACE (ST_AsWKB(ST_Normalize(geometry)) AS geometry)
  FROM read_parquet('data.parquet')
) AS t;
```

(the sum, not an XOR, so a duplicated row cannot cancel itself out) --
`row_hash()` detects whether the collection has a `geometry` column at all
and drops the `ST_Normalize`/`REPLACE` clause for a table-only collection
such as `ofac-sdn-vessels-aircraft`. If the new hash matches
`tools/refresh_state.json`'s `last_row_hash`, the run rolls the
extraction back (see "Rollback" below), records that it checked, and
publishes nothing. The next run's probe will very likely see the same
unchanged value and skip the extract entirely.

## Rollback

Because none of the unmodified builders under `tools/collections/` support
writing to a scratch directory, `tools/refresh.py` backs up a
collection's two output directories -- `catalog/<path>/` and
`staging/publish/<path>/` -- to `staging/tmp/refresh-backup-<id>-*`
*before* calling the builder, not after. On an unchanged row hash, a
failed gate, or any exception, it restores both directories from that
backup and discards it. The other collections in the run are unaffected;
one collection's rollback happens inside its own `try`/`except` in
`main()`'s loop over `process()`.

## Versions

`AGENTS.md` ("Generated files") already forbids a data file under
`catalog/`; `tests/test_boundary.py` enforces it. So the version archive
described by the skill (`<coll>/versions/<version>.parquet`, one
`version-<date>` asset with role `archive` per earlier version) lives
under `staging/publish/<path>/versions/`, exactly where this catalog
already stages the *current* GeoParquet and PMTiles outside git. Only the
*asset entry* -- a few lines of JSON naming that file -- goes into
`collection.json`, which does live in `catalog/` because it is metadata,
not data. `tools/upload_data.py` (unmodified) publishes
`staging/publish/<path>/versions/<date>.parquet` under the same bucket
prefix as the current file, so it becomes reachable at
`.../<id>/versions/<date>.parquet` once published -- the same URL shape
the skill's reference catalogs use.

`record_version()` also copies forward every earlier `version-*` asset
the *previous* `collection.json` carried, because the builder that just
ran knows nothing about version history; it only ever writes a fresh
`collection.json` for the current version.

The version label is the UTC date of the run; a second forced run on the
same day gets `<date>-2`, exactly as the skill specifies.

## Gate

After a changed row hash and a successful archive/record step,
`tools/refresh.py` runs the whole of `tests/run_all.py` -- the same gate
CI runs on a pull request, folding in the skill's separate "check the
styles" step rather than duplicating `tests/test_styles.py`'s legend
logic here. A gate failure rolls the collection back; the run continues
with the rest.

## Publish

`tools/refresh.py` calls the catalog's own `tools/upload_data.py --confirm`
and then `tools/publish.py --confirm`, unmodified, in that order --
archives and new data first, metadata last, per the skill. `--no-publish`
skips this call so the extract/gate steps can be tested without AWS
credentials at all (see "Running it" above); the scheduled workflow uses
exactly that split (see below).

## Credentials

The scheduled workflow (`.github/workflows/refresh.yml`) requests
credentials **after** `tools/refresh.py --no-publish` has already
extracted, hashed, archived, recorded and gated every due collection on
the runner's disk -- the same OIDC exchange `publish.yml` already uses,
with no stored key:

- Web-identity token comes from GitHub's own OIDC provider
  (`id-token: write` on the `refresh` job only).
- `aws-actions/configure-aws-credentials` exchanges it for
  `arn:aws:iam::${{ vars.SOURCE_SA_ID }}:role/FullAccess`, scoped to
  `https://data.source.coop` (`audience` and `sts-endpoint`), the same
  role `publish.yml` assumes.
- The token is short-lived and covers only the two publish calls
  (`tools/upload_data.py --confirm`, `tools/publish.py --confirm`) that
  follow it in the same job.
- The `commit` job that follows has **no** cloud credentials at all --
  only `contents: write`, to push the metadata the `refresh` job staged
  and uploaded as a workflow artifact.

No key or token is ever written into this repository, `catalog/`, or a
URL the metadata records (`AGENTS.md` "Environment notes").

## The scheduled workflow

`.github/workflows/refresh.yml` runs on a daily cron (`17 3 * * *` UTC,
an off-the-hour minute to dodge GitHub's scheduling crowd) and on
`workflow_dispatch` with `collections`, `force` and `dry_run` inputs. It
shares `publish.yml`'s `catalog-write` concurrency group
(`cancel-in-progress: false`), so a scheduled refresh and a
metadata-merge publish never run at once -- there is only ever one
writer to the bucket.

Three jobs:

1. **`refresh`** -- checkout, install deps, `tools/refresh.py --no-publish`
   (or `--dry-run`), upload the staged `catalog/` + `staging/publish/` +
   `tools/refresh_state.json` as a workflow artifact, sign in late, then
   `tools/upload_data.py --confirm` / `tools/publish.py --confirm` /
   `tools/check_sync.py`.
2. **`commit`** -- `contents: write`, no cloud credentials, `needs: refresh`.
   Downloads the artifact and commits/pushes `catalog/` and
   `tools/refresh_state.json`.
3. **`notify-failure`** -- opens one issue titled "Scheduled refresh
   failed," or comments on the existing open one, when either job above
   fails.

## Compute for the job

Per the skill's "Compute for the job," measured or reasoned per
collection rather than assumed:

- **Everything in `tools/refresh.json` fits a free GitHub-hosted
  runner (14 GB disk).** The one collection close to the edge is
  `gdelt-conflict-events`: `tools/build_all.sh` already measures and
  documents it as *not* heavy (about 255 MB in transit, a 42-minute cold
  build, a 60-second warm rebuild) and explicitly excludes it from
  `--skip-heavy`, unlike the rest of the `gdelt-*` builders. `min_days=1`
  on it matches a once-daily rebuild of that specific slice.
- **The genuinely heavy GDELT work is out of scope here because it is
  not built yet.** `AGENTS.md`'s "about 25 GB of Parquet once built, much
  more in transit" and "must run in a cloud workspace" describe the full
  archive (`gdelt-events`) and the GKG step (`gdelt-gkg-conflict`,
  `gdelt-gkg-locations`), all `"built": false` in
  `tools/sources.d/gdelt.json`. None of them has a `tools/refresh.json`
  entry, because none of them has a collection to refresh yet. When one
  is built, give it its own entry and reassess against this same 14 GB
  budget before scheduling it -- do not assume it fits.
- **The 8 GUR collections, the 2 sanctions lists, `cir-sudan-witness`,
  `ukraine-air-raid-alerts`, `crowd-counting-consortium`, the 3 UCDP
  datasets, the 4 UNOSAT slices and `firms-conflict-fires`** are all
  small downloads (single-digit to low tens of MB, or small paginated
  API responses) against a 14 GB disk; none of them has been measured to
  come close to the limit.
- **`all-conflict-events`** merges 4 already-built collections (under 1 M
  rows combined) and does not re-download anything; it fits comfortably.
- **`sanctioned-vessels`** has no builder yet (`"built": false`); its
  `tools/refresh.json` entry documents the dependency so a future builder
  is picked up automatically, and `tools/refresh.py` reports "not built
  yet; skipping" rather than failing when it finds no
  `catalog/.../sanctioned-vessels/collection.json`.

**Collections this catalog deliberately never schedules**, because the
task that set up this tooling named them out of scope, not because they
would not fit: the 8 `reference` collections (no data of their own to
refresh), `priogrid-cells` and `icij-offshore-leaks` (effectively
static).

## Failure handling

The same table as the skill, with this catalog's specifics:

| Situation | What happens here |
|---|---|
| The probe fails (network error, unexpected response shape) | `decide_due()` returns `(False, ...)`; the collection is reported "not due" with the failure in the reason. The next scheduled run retries. |
| The row count or row hash moved during the extract (the producer edited while this ran) | Not separately detected yet -- `tools/refresh.py` trusts one extract per run. A future improvement is a before/after row-count check around `run_builder()`, as the skill recommends; today a mid-extract edit would show up as an ordinary "changed" version, not a discarded one. |
| The new rows break a style | Caught by the gate (`tests/run_all.py` includes `tests/test_styles.py`); `run_gate()` returning `False` raises, which rolls the collection back. |
| The archived file does not match its checksum | Not yet implemented as a hard stop (`record_version()` trusts the local backup rather than re-downloading and re-verifying from the bucket); see "Gaps and future work" below. |
| The bucket holds a version missing from git | `tools/check_sync.py` (run at the end of the `refresh` job) already detects this across the whole catalog; a mismatch fails that job, which blocks the `commit` job behind it (`needs: refresh`), exactly as intended. |
| The source has no edit signal | `probe: "none"`; every due run re-extracts and the row hash decides whether to publish (see "Skip versions that change nothing"). |
| A builder is missing (not built yet) | `decide_due()` returns "not built yet; skipping" for the `derived` probe; a non-derived collection with no builder raises in `run_builder()`, which is caught and rolled back like any other failure. |

## Gaps and future work

Being direct about what this first pass does not yet do, so a future
change does not have to rediscover it:

- No before/after row-count check around the extract itself (skill step
  3's "Read the row count before and after the extract. When the two
  differ, the publisher edited during the extract. Discard it and let the
  next run retry.") `tools/refresh.py` only compares the *finished*
  extract's row hash against the *previous* run's, not two counts taken
  moments apart within the same run.
- `record_version()` does not re-download the outgoing file from the
  bucket and verify it against the live `collection.json`'s
  `file:checksum` before archiving it (skill step 6); it trusts the local
  `staging/publish/` copy this same checkout last wrote. On a fresh
  checkout with no local staging tree, there is nothing to archive at
  all for that run's first version -- correct, since there is no
  outgoing file to displace.
- `portolan-cli#1131` (linked from the skill) tracks Portolan's own
  decision on a canonical versions layout; this catalog's
  `staging/publish/<path>/versions/` placement is a direct adaptation of
  the skill's `<coll>/versions/` layout to this catalog's "no data in
  git" rule, not a claim that it is the final answer.
