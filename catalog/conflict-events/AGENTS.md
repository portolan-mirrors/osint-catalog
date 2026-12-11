# AGENTS.md — Conflict events

What this subcatalog holds. Column-level detail, join keys and tested queries are
in each collection's own `AGENTS.md`; rules that hold across the catalog are in the
[catalog agent guide](../AGENTS.md).

Self: `https://data.source.coop/portolan-mirrors/osint-catalog/conflict-events/catalog.json`

| id | Collection | License | Class | Mode | Rows | Data file |
|---|---|---|---|---|---:|---|
| `conflict-events/ucdp-ged` | UCDP Georeferenced Event Dataset (GED) | CC-BY-4.0 | `open` | `mirror` | 417,968 | `https://data.source.coop/portolan-mirrors/osint-catalog/conflict-events/ucdp-ged/ucdp-ged.parquet` |
| `conflict-events/ucdp-candidate` | UCDP Candidate Events Dataset | CC-BY-4.0 | `open` | `mirror` | 2,418 | `https://data.source.coop/portolan-mirrors/osint-catalog/conflict-events/ucdp-candidate/ucdp-candidate.parquet` |
| `conflict-events/ucdp-violent-political-protest` | UCDP Violent Political Protest (VPP) GED | CC-BY-4.0 | `open` | `mirror` | 1,429 | `https://data.source.coop/portolan-mirrors/osint-catalog/conflict-events/ucdp-violent-political-protest/ucdp-violent-political-protest.parquet` |
| `conflict-events/crowd-counting-consortium` | Crowd Counting Consortium (CCC) U.S. protest events | CC0-1.0 | `open` | `mirror` | 63,147 | `https://data.source.coop/portolan-mirrors/osint-catalog/conflict-events/crowd-counting-consortium/crowd-counting-consortium.parquet` |
| `conflict-events/priogrid-cells` | PRIO-GRID cells | ODC-By-1.0 | `open` | `mirror` | 259,200 | `https://data.source.coop/portolan-mirrors/osint-catalog/conflict-events/priogrid-cells/priogrid-cells.parquet` |
| `conflict-events/views-forecasts` | VIEWS fatality forecasts on PRIO-GRID | CC-BY-SA-4.0 | `share-alike` | `mirror` | 471,960 | `https://data.source.coop/portolan-mirrors/osint-catalog/conflict-events/views-forecasts/views-forecasts.parquet` |

A collection id is its path from the catalog root, as the Portolan spec requires for a nested collection: `conflict-events/ucdp-ged`, not `ucdp-ged`.
