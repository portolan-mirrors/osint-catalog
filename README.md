# osint-catalog

The git-backed [Portolan](https://www.portolan-sdi.org/) catalog of
open-source intelligence (OSINT) geodata, in cloud-native GeoParquet and
PMTiles, with map styles, agent guides and cross-source products. It
covers:

- conflict events;
- the GDELT event archive;
- the Russian shadow fleet and sanctions lists;
- satellite damage assessments;
- OSINT investigations;
- frontlines;
- conflict signals such as fires and air-raid alerts.

Planned home: **source.coop/portolan-mirrors/osint-catalog**. Not built
or published yet. See [docs/HANDOFF.md](docs/HANDOFF.md).

| Subcatalog | What it holds |
|---|---|
| `conflict-events/` | UCDP GED and Candidate, POLECAT, Crowd Counting Consortium, VIEWS forecasts on PRIO-GRID |
| `gdelt/` | the full GDELT 2.0 Events archive, its conflict slice and H3 grid, plus Mentions and a slim GKG for conflict events |
| `shadow-fleet-sanctions/` | GUR war-sanctions shadow fleet, OFAC and UK sanctions vessels, a cross-list crosswalk |
| `damage-assessments/` | conflict slices of the [UNOSAT Portolan catalog](https://source.coop/portolan-mirrors/unosat) |
| `investigations/` | Bellingcat Ukraine civilian harm, CIR Sudan Witness, GeoConfirmed, ICIJ Offshore Leaks |
| `frontlines/` | DeepStateMap and ISW control of terrain (link-only) |
| `signals/` | conflict-zone slice of the [FIRMS Portolan catalog](https://source.coop/portolan-mirrors/firms-catalog), Ukraine air-raid alerts |
| `reference/` | pointers to the Portolan catalogs this one joins to |

## Licenses differ by collection

The sources range from public domain to "no license granted". Each
collection is marked with one of these classes:

- `open`
- `share-alike`
- `noncommercial`
- `rights-reserved`: hosted with attribution and a takedown notice, with
  no license granted
- `link-only`: metadata and links only, because the terms forbid
  mirroring

Its README opens with the producer's terms. Check them before you use the
data. ACLED is not here: its terms forbid redistribution.

## Layout

| Path | What it is | Published? | In git? |
|---|---|---|---|
| `docs/research/` | one cited dossier per theme | never | yes |
| `docs/registry-reuse.md` | what other Portolan catalogs already publish | never | yes |
| `tools/sources.d/` | draft registry, one entry per proposed collection | never | yes |
| `tools/gur/`, `tests/gur/` | the GUR shadow-fleet scraper and its tests | never | yes |
| `catalog/` | STAC JSON, READMEs, agent guides, styles (after the first build) | yes, 1:1 | yes |
| `staging/` | built GeoParquet and PMTiles | yes, by `upload_data.py` | no |
| `sources/` | downloads from each producer | **never** | no |

## Building

Open the repository in Claude Code and ask it to start the build. It
reads [AGENTS.md](AGENTS.md), [docs/HANDOFF.md](docs/HANDOFF.md) and
[docs/BUILDER_BRIEF.md](docs/BUILDER_BRIEF.md), which say what to build
in which order.

## License

Tooling and catalog metadata: Apache-2.0. Data: each collection's own
terms, stated in its `collection.json` and README.
