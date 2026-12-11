<!-- ops-sync:begin — synced from portolan-sdi/portolan-ops. Edit there, not here. -->
# Portolan agent norms

All agents MUST read this document before starting work, with no exceptions, ever. (Claude Code does not read `AGENTS.md` but imports this file via a one-line `CLAUDE.md`.) Most of this content is synced downstream from `portolan-ops`. Put repo-specific instructions in `AGENTS.md`, never in `CLAUDE.md`, which the sync overwrites.

## Ground rules

Agents MUST read the complete contents of [norms](https://github.com/portolan-sdi/portolan-ops/blob/main/norms) and [policies](https://github.com/portolan-sdi/portolan-ops/blob/main/policies/) before starting work, with no exceptions, ever.

The [portolan-spec](https://github.com/portolan-sdi/portolan-spec) repo is the absolute ground truth for the Portolan spec. All other tools are downstream of it.

Before documenting any command, flag, or API, verify that it exists.

Use conventional commits always.

All tickets and PRs MUST follow the [templates](https://github.com/portolan-sdi/portolan-ops/blob/main/templates/).

GitHub applies issue forms only in the web UI. With `gh issue create`, write each form field as a `### <field label>` heading, in the form's order. Include `### Priority` with one of `P0` to `P3` from the [priority rubric](https://github.com/portolan-sdi/portolan-ops/blob/main/norms/repos.md#priority). Pass the form's type label with `--label`, and pass the body with `--body-file`. The writing hook denies a body that skips its form, and issue governance flags one.

## Org-wide facts

The canonical homepage is <https://www.portolan-sdi.org/>. Canonical URLs live in [copy/urls.md](https://github.com/portolan-sdi/portolan-ops/blob/main/copy/urls.md). Do not hardcode variants.

Community discussion happens in the [Portolan Google Group](https://groups.google.com/g/portolan) and the [Portolan channel](https://cloudnativegeo.slack.com/archives/C0A1JBH9529) in Cloud-Native Geo Slack. Planning happens in [org-level GitHub projects](https://github.com/orgs/portolan-sdi/projects/1).

Files between `ops-sync` markers are synced from [portolan-ops](https://github.com/portolan-sdi/portolan-ops). They are overwritten on every sync run. To change one, edit it in portolan-ops.

One canonical home per fact. If a value like a color, URL, or policy line exists in portolan-ops, link to it rather than copying it.
<!-- ops-sync:end -->

## This Repository

The git-backed Portolan catalog of open-source intelligence (OSINT)
geodata: conflict and political-violence events, the GDELT event archive,
the Russian shadow fleet and sanctions lists, satellite damage
assessments, OSINT investigations, frontlines and conflict signals (fires,
air-raid alerts). It will publish to `s3://portolan-mirrors/osint-catalog`,
served at https://data.source.coop/portolan-mirrors/osint-catalog.

The catalog exists to **put OSINT layers in one place, on one map, joined
to each other**. A reader asks: what happened here, when, who reported it,
was there damage, were there fires, which sanctioned ships called at the
port nearby. Every design choice serves that question.

**Status: scaffold only.** No builders, no `catalog/`, no data. Read
[docs/HANDOFF.md](docs/HANDOFF.md) first: it holds the build order, the
decisions already made, and the first-build checklist.

### Read before you change anything

1. [docs/HANDOFF.md](docs/HANDOFF.md): status, decisions, phases, next steps.
2. [docs/BUILDER_BRIEF.md](docs/BUILDER_BRIEF.md): tooling to copy from the
   sibling catalogs, and the rules every builder follows.
3. [docs/research/](docs/research/): one cited dossier per group. Every
   column description and every claim in the published docs must trace to
   a dossier, to the producer's own pages, or to a query run at build time.
   Claims marked **UNVERIFIED** must be checked on the source page before a
   builder relies on them.
4. `tools/sources.d/*.json`: the draft registry, one entry per proposed
   collection: group, tier, mode, license class, source URLs. Every entry
   starts at `built: false`.
5. [docs/registry-reuse.md](docs/registry-reuse.md): what the Portolan
   registry already holds. **Do not re-mirror a dataset another Portolan
   catalog already publishes.** Reference it or build an OSINT slice of it.

### Skills to use

- `portolan:git-backed-catalog` for repository shape, CI and publishing.
- `portolan:portolan-bootstrap` for each source: research, conversion,
  documentation, styles.
- `portolan:reading-portolan` to query upstream Portolan catalogs (FIRMS,
  UNOSAT) when you build a slice.
- `portolan:portolan-thumbnails` for thumbnails.
- `portolan:catalog-grader` before you call the catalog done.
- `portolan:automated-catalog-updates` once the monthly and daily feeds
  (UCDP Candidate, GDELT, GUR) are built.

### Siblings to copy

The layout and tooling copy
[portolan-mirrors/maritime-data-catalog](https://github.com/portolan-mirrors/maritime-data-catalog)
(newest, with raster and partition support), which copies
[portolan-mirrors/global-airports-catalog](https://github.com/portolan-mirrors/global-airports-catalog).
Same maintainer, same gates. Do not invent tooling the siblings have: copy
and rename (see the brief). Their `AGENTS.md` sections "Generated files",
"Builders" and "Publishing" apply here unless this file says otherwise.

### Catalog shape: subcatalogs by theme, licenses up front

Groups split by **what the data is**. A collection lives at
`catalog/<group>/<id>/`, and its STAC id is `<group>/<id>`. The id names
the source (`ucdp-ged`, `gur-vessels`, `unosat-gaza-damage`), so several
sources for one theme sit side by side and the reader can compare them.

| Group | Holds |
|---|---|
| `conflict-events` | UCDP GED and Candidate, POLECAT, Crowd Counting Consortium, VIEWS forecasts on PRIO-GRID |
| `gdelt` | the GDELT 2.0 Events archive, its conflict slice and H3 grid, Mentions and a slim GKG for conflict events |
| `shadow-fleet-sanctions` | GUR war-sanctions shadow fleet (vessels, ports, port visits, companies, masters), OFAC and UK sanctions vessels and aircraft, a cross-list vessel crosswalk |
| `damage-assessments` | OSINT slices of the UNOSAT Portolan catalog (Gaza, Ukraine, Sudan, Syria) |
| `investigations` | Bellingcat Ukraine civilian harm, CIR Sudan Witness, GeoConfirmed, ICIJ Offshore Leaks |
| `frontlines` | DeepStateMap and ISW control of terrain (link-only) |
| `signals` | OSINT slices of the FIRMS Portolan catalog for conflict zones, Ukraine air-raid alerts |
| `reference` | pointers to the Portolan catalogs this one joins to: admin boundaries, population, energy infrastructure, Overture |

The featured entry point, `all-conflict-events`, sits at the catalog root
(the airports `all-airports` pattern: a registry entry with no `group`).

### Three collection modes

Each registry entry has a `mode`:

- `mirror`: this catalog downloads the producer's data, converts it and
  hosts it.
- `slice`: the upstream data **already exists as a Portolan catalog** in
  the registry. This catalog hosts a filtered subset (an area, a period, a
  layer type) with OSINT-specific columns, styles and docs. The slice links
  back with `rel: derived_from` to the upstream collection, names the
  upstream catalog as a `producer`-side provider alongside the original
  producer, and states the filter in `processing_notes`. The slice never
  replaces the upstream; its README opens by naming it.
- `reference`: no data here. `collection.json`, README and AGENTS.md
  point at the upstream Portolan collection (`rel: related` plus
  `rel: via`) and give a tested DuckDB recipe that joins it to this
  catalog's collections. Use this for join layers (boundaries,
  population, GEM, Overture).
- `link-only`: no data, because the producer's terms forbid mirroring.
  `collection.json`, README and AGENTS.md only, with a `source` link to
  the producer, a `license` link to the terms, and a `related` link to the
  closest open alternative in this catalog.

### Licenses: prominent, not structural

Every registry entry has a `license_class`:

- `open`: public domain, CC0, CC BY, OGL, GDELT's terms.
- `share-alike`: ODbL, CC BY-SA.
- `noncommercial`: any NC term.
- `rights-reserved`: this catalog hosts the data, but **the producer has
  granted no license**. The data is published for research,
  journalism and sanctions-compliance use, with the producer's attribution
  and a takedown contact. This is a maintainer decision (see HANDOFF).
- `link-only`: the terms forbid redistribution, so no data assets.

Rules:

- The root README and description carry a **Licenses** section: what each
  class means, and a table of every collection with its group, license
  and class. `tools/make_catalog.py` generates it from the registry. Each
  group README carries the same table filtered to its collections.
- A collection's README and description open with a license line in the
  producer's words, with the URL. `noncommercial`, `rights-reserved` and
  `link-only` collections put a **bold notice** first. A `rights-reserved`
  notice says: no license granted, all rights remain with the producer,
  published for research use, takedown on request to the host contact.
- Add a STAC keyword per class (`license:open`, `license:share-alike`,
  `license:noncommercial`, `license:rights-reserved`,
  `license:link-only`).
- Derived collections list every input license and take the most
  restrictive class of their inputs. `all-conflict-events` takes **open
  and share-alike inputs only**, so the featured layer stays usable by
  anyone.

### Personal data and safety

OSINT data names people and places where people were hurt.

- `gur-masters` drops `dob` and `tin`. It keeps the name, citizenship and
  the vessel link, which GUR publishes as a sanctions designation.
- Do not add columns that identify victims. Bellingcat, CIR and UNOSAT
  data stays at the granularity the producer published. Do not
  geocode more precisely than the source.
- Every collection with incident data states in its README what it must
  not be used for (targeting, harassment), and that positions are as
  reported by the producer and unverified by this catalog.

### Generated files: edit the generator

As in the siblings, `tools/make_catalog.py` and
`tools/collections/build_<id>.py` generate everything under `catalog/`.
Edit the generator, not the output.

### Environment notes

The maintainer's Mac is short of disk. GDELT (about 25 GB of Parquet once
built, much more in transit) and the GKG step must run in a cloud
workspace. GKG zips came back as 0-byte responses from the maintainer's
network on 2026-12-11; Events zips downloaded fine. Builders re-download
everything, so a fresh checkout rebuilds with `tools/build_all.sh`, and
`tools/build_all.sh --skip-heavy` skips GDELT. Never write a key or token
into this repository, into `catalog/`, or into a URL the metadata records.
Pass it in the environment.

### Working efficiently

The ops sync overwrites `CLAUDE.md`, so these notes live here.

- `sources/` and `staging/` hold downloads and built data. Query them with
  DuckDB, never read them (`.claude/settings.json` denies it).
- `catalog/` is generated: edit the builder, not the output.
- Dossiers in `docs/research/` are long: grep for the source you need.
- `tests/gur/fixtures/` holds saved GUR HTML pages for tests; never read them.
- `tools/scaffold/` made the first registry drafts; edit `tools/sources.d/*.json` directly now.
- Run one test file (`python3 tests/test_queries.py`) before
  `python3 tests/run_all.py`.
